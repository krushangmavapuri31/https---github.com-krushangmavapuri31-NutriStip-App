"""
NutriSnap Subscription Router
================================
REST API endpoints for Razorpay subscription management.

All business logic is delegated to subscription_service — NO domain logic here.

Endpoints:
    POST /subscriptions/create   — Create a new Razorpay subscription
    GET  /subscriptions/status   — Check current premium status
    POST /subscriptions/cancel   — Cancel an active subscription
    POST /subscriptions/webhook  — Razorpay webhook receiver (no auth)
"""

import logging

from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.api.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.subscription_schema import (
    SubscriptionCreateRequest,
    SubscriptionCreateResponse,
    SubscriptionStatusResponse,
    SubscriptionCancelRequest,
    SubscriptionCancelResponse,
)
from app.services import subscription_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/subscriptions", tags=["Subscriptions"])


# =============================================================================
#  POST /subscriptions/create
# =============================================================================

@router.post(
    "/create",
    response_model=SubscriptionCreateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a Razorpay subscription",
    description=(
        "Initiates a new Razorpay subscription for the authenticated user. "
        "Returns the Razorpay subscription ID which must be used with the "
        "Razorpay Checkout SDK on the client to complete payment. "
        "The subscription remains in 'pending' status until the "
        "'subscription.activated' webhook is received."
    ),
    responses={
        201: {"description": "Subscription created (pending payment)."},
        401: {"description": "Not authenticated."},
        409: {"description": "Active subscription already exists."},
        502: {"description": "Razorpay gateway error."},
    },
)
def create_subscription(
    payload: SubscriptionCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SubscriptionCreateResponse:
    return subscription_service.create_razorpay_subscription(
        db=db,
        user_id=current_user.id,
        payload=payload,
    )


# =============================================================================
#  GET /subscriptions/status
# =============================================================================

@router.get(
    "/status",
    response_model=SubscriptionStatusResponse,
    status_code=status.HTTP_200_OK,
    summary="Check premium subscription status",
    description=(
        "Returns whether the authenticated user currently has an active "
        "premium subscription, along with the full subscription details."
    ),
    responses={
        200: {"description": "Current subscription status."},
        401: {"description": "Not authenticated."},
    },
)
def get_subscription_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SubscriptionStatusResponse:
    return subscription_service.check_user_subscription(
        db=db,
        user_id=current_user.id,
    )


# =============================================================================
#  POST /subscriptions/cancel
# =============================================================================

@router.post(
    "/cancel",
    response_model=SubscriptionCancelResponse,
    status_code=status.HTTP_200_OK,
    summary="Cancel active subscription",
    description=(
        "Cancels the user's active Razorpay subscription. By default the "
        "subscription remains active until the end of the current billing "
        "period. Set `cancel_at_cycle_end` to false for immediate cancellation."
    ),
    responses={
        200: {"description": "Subscription cancelled."},
        401: {"description": "Not authenticated."},
        404: {"description": "No active subscription found."},
        502: {"description": "Razorpay gateway error."},
    },
)
def cancel_subscription(
    payload: SubscriptionCancelRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SubscriptionCancelResponse:
    return subscription_service.cancel_subscription(
        db=db,
        user_id=current_user.id,
        cancel_at_cycle_end=payload.cancel_at_cycle_end,
    )


# =============================================================================
#  POST /subscriptions/webhook — Razorpay Webhook Receiver
# =============================================================================

@router.post(
    "/webhook",
    status_code=status.HTTP_200_OK,
    summary="Razorpay webhook receiver",
    description=(
        "Receives and processes Razorpay webhook events. "
        "This endpoint does NOT require JWT authentication but validates "
        "the `X-Razorpay-Signature` header using HMAC-SHA256. "
        "Handled events: subscription.activated, subscription.charged, "
        "subscription.cancelled."
    ),
    responses={
        200: {"description": "Webhook processed."},
        400: {"description": "Invalid signature or payload."},
    },
    include_in_schema=False,  # Hide from public API docs
)
async def razorpay_webhook(
    request: Request,
    db: Session = Depends(get_db),
) -> JSONResponse:
    # 1. Read raw body for signature verification
    raw_body: bytes = await request.body()

    # 2. Validate signature
    signature = request.headers.get("X-Razorpay-Signature", "")
    if not signature:
        logger.warning("Webhook received without X-Razorpay-Signature header")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"status": "error", "message": "Missing signature header."},
        )

    if not subscription_service.verify_webhook_signature(raw_body, signature):
        logger.warning("Webhook signature verification failed")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"status": "error", "message": "Invalid signature."},
        )

    # 3. Parse payload
    import json
    try:
        body = json.loads(raw_body)
    except json.JSONDecodeError:
        logger.error("Webhook body is not valid JSON")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"status": "error", "message": "Invalid JSON body."},
        )

    event: str = body.get("event", "")
    payload: dict = body.get("payload", {})

    logger.info("Razorpay webhook received: event=%s", event)

    # 4. Dispatch to service
    try:
        subscription_service.process_webhook_event(db=db, event=event, payload=payload)
    except Exception as exc:
        logger.exception("Error processing webhook event '%s': %s", event, exc)
        # Return 200 even on internal errors to prevent Razorpay retries
        # for truly broken events. Log the error for investigation.
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status": "error", "message": "Internal processing error."},
        )

    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"status": "ok"},
    )
