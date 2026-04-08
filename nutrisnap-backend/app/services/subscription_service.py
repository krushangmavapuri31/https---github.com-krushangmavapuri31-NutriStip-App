"""
NutriSnap Subscription Service
================================
Business-logic layer for Razorpay subscription lifecycle management.

Responsibilities:
  - Creating subscriptions via the Razorpay API
  - Verifying webhook signatures
  - Activating / charging / cancelling subscriptions
  - Checking premium access for any user
"""

from __future__ import annotations

import hmac
import hashlib
import logging
from datetime import datetime, timedelta, timezone
from typing import Optional

import razorpay
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import (
    NutriSnapException,
    ResourceNotFoundError,
)
from app.models.subscription import Subscription, SubscriptionTier
from app.models.user import User
from app.schemas.subscription_schema import (
    PlanType,
    SubscriptionStatus,
    SubscriptionCreateRequest,
    SubscriptionResponse,
    SubscriptionCreateResponse,
    SubscriptionStatusResponse,
    SubscriptionCancelResponse,
)

logger = logging.getLogger(__name__)


# =============================================================================
#  Razorpay Client Singleton
# =============================================================================

def _get_razorpay_client() -> razorpay.Client:
    """
    Build and return a configured Razorpay client.
    The client is intentionally NOT cached at module level so settings
    can be swapped during testing.
    """
    client = razorpay.Client(
        auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
    )
    return client


# =============================================================================
#  Plan ID Mapping
# =============================================================================

def _get_plan_id(plan_type: PlanType) -> str:
    """
    Map internal plan types to Razorpay plan IDs configured in settings.
    Razorpay plans must be pre-created via Dashboard or API.
    """
    mapping = {
        PlanType.MONTHLY: settings.RAZORPAY_PLAN_ID_MONTHLY,
        PlanType.YEARLY: settings.RAZORPAY_PLAN_ID_YEARLY,
    }
    plan_id = mapping.get(plan_type)
    if not plan_id:
        raise NutriSnapException(
            status_code=400,
            detail=f"No Razorpay plan configured for plan_type='{plan_type.value}'.",
            error_code="INVALID_PLAN",
        )
    return plan_id


# =============================================================================
#  1. Create Razorpay Subscription
# =============================================================================

def create_razorpay_subscription(
    db: Session,
    user_id: int,
    payload: SubscriptionCreateRequest,
) -> SubscriptionCreateResponse:
    """
    Create a Razorpay subscription and persist it locally with status=PENDING.

    Steps:
      1. Check for an existing active/pending subscription.
      2. Call Razorpay API to create a subscription object.
      3. Upsert the local Subscription row.
      4. Return the Razorpay subscription ID so the client can complete checkout.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise ResourceNotFoundError("User")

    # Block duplicate active subscriptions
    existing = (
        db.query(Subscription)
        .filter(
            Subscription.user_id == user_id,
            Subscription.status.in_(["active", "pending"]),
        )
        .first()
    )
    if existing and existing.status == "active":
        raise NutriSnapException(
            status_code=409,
            detail="You already have an active subscription.",
            error_code="SUBSCRIPTION_EXISTS",
        )

    # If there's a stale pending subscription, cancel it on Razorpay first
    if existing and existing.status == "pending" and existing.razorpay_subscription_id:
        try:
            client = _get_razorpay_client()
            client.subscription.cancel(existing.razorpay_subscription_id)
            logger.info(
                "Cancelled stale pending Razorpay subscription %s",
                existing.razorpay_subscription_id,
            )
        except Exception:
            logger.warning(
                "Could not cancel stale Razorpay sub %s — continuing anyway",
                existing.razorpay_subscription_id,
            )

    # --- Call Razorpay API ---
    client = _get_razorpay_client()
    plan_id = _get_plan_id(payload.plan_type)

    rz_payload: dict = {
        "plan_id": plan_id,
        "total_count": 12 if payload.plan_type == PlanType.MONTHLY else 5,
        "quantity": 1,
        "notes": {
            "user_id": str(user_id),
            "user_email": user.email,
            "plan_type": payload.plan_type.value,
        },
    }

    try:
        rz_sub = client.subscription.create(rz_payload)
    except razorpay.errors.BadRequestError as exc:
        logger.error("Razorpay subscription creation failed: %s", exc)
        raise NutriSnapException(
            status_code=502,
            detail="Payment gateway error. Please try again later.",
            error_code="RAZORPAY_ERROR",
        )
    except Exception as exc:
        logger.exception("Unexpected error calling Razorpay: %s", exc)
        raise NutriSnapException(
            status_code=502,
            detail="Payment gateway error. Please try again later.",
            error_code="RAZORPAY_ERROR",
        )

    rz_subscription_id: str = rz_sub["id"]
    short_url: Optional[str] = rz_sub.get("short_url")

    # --- Upsert local row ---
    if existing:
        subscription = existing
    else:
        subscription = Subscription(user_id=user_id)
        db.add(subscription)

    subscription.razorpay_subscription_id = rz_subscription_id
    subscription.tier = SubscriptionTier.PREMIUM
    subscription.plan_type = payload.plan_type.value
    subscription.status = SubscriptionStatus.PENDING.value
    subscription.start_date = None
    subscription.end_date = None
    subscription.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(subscription)

    logger.info(
        "Created Razorpay subscription %s for user %s (plan=%s)",
        rz_subscription_id,
        user_id,
        payload.plan_type.value,
    )

    return SubscriptionCreateResponse(
        subscription=SubscriptionResponse.model_validate(subscription),
        razorpay_subscription_id=rz_subscription_id,
        short_url=short_url,
    )


# =============================================================================
#  2. Verify Webhook Signature
# =============================================================================

def verify_webhook_signature(raw_body: bytes, signature: str) -> bool:
    """
    Verify the ``X-Razorpay-Signature`` header using HMAC-SHA256.
    Returns True if the signature is valid.
    """
    expected = hmac.new(
        key=settings.RAZORPAY_WEBHOOK_SECRET.encode("utf-8"),
        msg=raw_body,
        digestmod=hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)


# =============================================================================
#  3. Activate Subscription (webhook: subscription.activated)
# =============================================================================

def activate_subscription(
    db: Session,
    razorpay_subscription_id: str,
    current_start: Optional[int] = None,
    current_end: Optional[int] = None,
) -> None:
    """
    Mark a subscription as active after Razorpay confirms payment.
    Called internally by the webhook handler.
    """
    subscription = (
        db.query(Subscription)
        .filter(Subscription.razorpay_subscription_id == razorpay_subscription_id)
        .first()
    )
    if not subscription:
        logger.warning(
            "activate_subscription: no local record for rz_sub=%s",
            razorpay_subscription_id,
        )
        return

    subscription.status = SubscriptionStatus.ACTIVE.value
    subscription.tier = SubscriptionTier.PREMIUM

    now = datetime.now(timezone.utc)
    subscription.start_date = (
        datetime.fromtimestamp(current_start, tz=timezone.utc)
        if current_start
        else now
    )

    if current_end:
        subscription.end_date = datetime.fromtimestamp(current_end, tz=timezone.utc)
        subscription.valid_until = subscription.end_date
    else:
        # Fallback: assume 30 days for monthly
        subscription.end_date = now + timedelta(days=30)
        subscription.valid_until = subscription.end_date

    subscription.updated_at = now
    db.commit()

    logger.info(
        "Subscription %s activated for user %s (valid until %s)",
        razorpay_subscription_id,
        subscription.user_id,
        subscription.valid_until,
    )


# =============================================================================
#  4. Handle Subscription Charged (webhook: subscription.charged)
# =============================================================================

def handle_subscription_charged(
    db: Session,
    razorpay_subscription_id: str,
    current_start: Optional[int] = None,
    current_end: Optional[int] = None,
) -> None:
    """
    Update billing period dates on recurring charge.
    """
    subscription = (
        db.query(Subscription)
        .filter(Subscription.razorpay_subscription_id == razorpay_subscription_id)
        .first()
    )
    if not subscription:
        logger.warning(
            "handle_subscription_charged: no local record for rz_sub=%s",
            razorpay_subscription_id,
        )
        return

    now = datetime.now(timezone.utc)

    if current_start:
        subscription.start_date = datetime.fromtimestamp(current_start, tz=timezone.utc)
    if current_end:
        subscription.end_date = datetime.fromtimestamp(current_end, tz=timezone.utc)
        subscription.valid_until = subscription.end_date

    subscription.status = SubscriptionStatus.ACTIVE.value
    subscription.updated_at = now
    db.commit()

    logger.info(
        "Subscription %s charged — new period until %s",
        razorpay_subscription_id,
        subscription.valid_until,
    )


# =============================================================================
#  5. Cancel Subscription
# =============================================================================

def cancel_subscription(
    db: Session,
    user_id: int,
    cancel_at_cycle_end: bool = True,
) -> SubscriptionCancelResponse:
    """
    Cancel the user's active subscription via Razorpay and update locally.

    Args:
        cancel_at_cycle_end: If True, keeps premium access until the current
            billing period expires. If False, terminates immediately.
    """
    subscription = (
        db.query(Subscription)
        .filter(
            Subscription.user_id == user_id,
            Subscription.status.in_(["active", "pending"]),
        )
        .first()
    )
    if not subscription:
        raise ResourceNotFoundError("Active subscription")

    # Cancel on Razorpay
    if subscription.razorpay_subscription_id:
        try:
            client = _get_razorpay_client()
            client.subscription.cancel(
                subscription.razorpay_subscription_id,
                {"cancel_at_cycle_end": 1 if cancel_at_cycle_end else 0},
            )
        except Exception as exc:
            logger.error(
                "Failed to cancel Razorpay subscription %s: %s",
                subscription.razorpay_subscription_id,
                exc,
            )
            raise NutriSnapException(
                status_code=502,
                detail="Could not cancel subscription with payment gateway.",
                error_code="RAZORPAY_CANCEL_ERROR",
            )

    subscription.status = SubscriptionStatus.CANCELLED.value
    if not cancel_at_cycle_end:
        subscription.tier = SubscriptionTier.FREE
        subscription.valid_until = datetime.now(timezone.utc)
    subscription.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(subscription)

    logger.info(
        "Subscription %s cancelled for user %s (at_cycle_end=%s)",
        subscription.razorpay_subscription_id,
        user_id,
        cancel_at_cycle_end,
    )

    return SubscriptionCancelResponse(
        subscription=SubscriptionResponse.model_validate(subscription),
        message=(
            "Subscription will end at the current billing period."
            if cancel_at_cycle_end
            else "Subscription cancelled immediately."
        ),
    )


# =============================================================================
#  6. Handle Webhook Cancellation (webhook: subscription.cancelled)
# =============================================================================

def handle_subscription_cancelled(
    db: Session,
    razorpay_subscription_id: str,
) -> None:
    """
    Process Razorpay's cancellation event — downgrade tier to FREE.
    """
    subscription = (
        db.query(Subscription)
        .filter(Subscription.razorpay_subscription_id == razorpay_subscription_id)
        .first()
    )
    if not subscription:
        logger.warning(
            "handle_subscription_cancelled: no local record for rz_sub=%s",
            razorpay_subscription_id,
        )
        return

    subscription.status = SubscriptionStatus.CANCELLED.value
    subscription.tier = SubscriptionTier.FREE
    subscription.updated_at = datetime.now(timezone.utc)
    db.commit()

    logger.info(
        "Subscription %s cancelled via webhook for user %s",
        razorpay_subscription_id,
        subscription.user_id,
    )


# =============================================================================
#  7. Check User Subscription (premium access gate)
# =============================================================================

def check_user_subscription(
    db: Session,
    user_id: int,
) -> SubscriptionStatusResponse:
    """
    Return the user's current subscription status and whether they have
    premium access.

    Premium access is granted when:
      - status == 'active'  AND
      - valid_until is in the future (or null, meaning indefinite)
    """
    subscription = (
        db.query(Subscription)
        .filter(Subscription.user_id == user_id)
        .order_by(Subscription.updated_at.desc())
        .first()
    )

    if not subscription:
        return SubscriptionStatusResponse(
            is_premium=False,
            message="No subscription found. You are on the Free plan.",
        )

    now = datetime.now(timezone.utc)
    is_premium = (
        subscription.status == SubscriptionStatus.ACTIVE.value
        and (
            subscription.valid_until is None
            or subscription.valid_until > now
        )
    )

    return SubscriptionStatusResponse(
        is_premium=is_premium,
        subscription=SubscriptionResponse.model_validate(subscription),
        message=(
            "You have an active Premium subscription."
            if is_premium
            else "Your subscription is not active."
        ),
    )


# =============================================================================
#  8. Process Webhook Event (dispatcher)
# =============================================================================

def process_webhook_event(db: Session, event: str, payload: dict) -> None:
    """
    Central dispatcher called by the router after signature verification.
    Routes to the appropriate handler based on the event name.
    """
    # Extract subscription entity from the nested payload
    subscription_entity = (
        payload.get("subscription", {}).get("entity", {})
    )
    rz_sub_id: Optional[str] = subscription_entity.get("id")
    current_start: Optional[int] = subscription_entity.get("current_start")
    current_end: Optional[int] = subscription_entity.get("current_end")

    if not rz_sub_id:
        logger.warning("Webhook event '%s' missing subscription ID — skipping", event)
        return

    if event == "subscription.activated":
        activate_subscription(db, rz_sub_id, current_start, current_end)

    elif event == "subscription.charged":
        handle_subscription_charged(db, rz_sub_id, current_start, current_end)

    elif event in ("subscription.cancelled", "subscription.completed"):
        handle_subscription_cancelled(db, rz_sub_id)

    else:
        logger.info("Unhandled Razorpay webhook event: %s", event)
