"""
NutriSnap Subscription Schemas
================================
Pydantic request / response models for the Razorpay subscription endpoints.
"""

from __future__ import annotations

import enum
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# =============================================================================
#  Enums
# =============================================================================

class PlanType(str, enum.Enum):
    """Available billing plans."""
    MONTHLY = "monthly"
    YEARLY = "yearly"


class SubscriptionStatus(str, enum.Enum):
    """Internal subscription statuses tracked in the database."""
    PENDING = "pending"
    ACTIVE = "active"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


# =============================================================================
#  Request Schemas
# =============================================================================

class SubscriptionCreateRequest(BaseModel):
    """Body sent by the client to create a new Razorpay subscription."""
    plan_type: PlanType = Field(
        ...,
        description="Billing cycle: 'monthly' or 'yearly'.",
        examples=["monthly"],
    )


class SubscriptionCancelRequest(BaseModel):
    """Body sent by the client to cancel an active subscription."""
    cancel_at_cycle_end: bool = Field(
        default=True,
        description=(
            "If true, the subscription stays active until the current billing "
            "period ends. If false, it is cancelled immediately."
        ),
    )


# =============================================================================
#  Response Schemas
# =============================================================================

class SubscriptionResponse(BaseModel):
    """Full subscription state returned to the client."""
    id: int
    user_id: int
    tier: str
    plan_type: Optional[str] = None
    status: str
    razorpay_subscription_id: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    valid_until: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SubscriptionCreateResponse(BaseModel):
    """Returned after a Razorpay subscription is created (pending payment)."""
    success: bool = True
    message: str = "Subscription created. Complete payment to activate."
    subscription: SubscriptionResponse
    razorpay_subscription_id: str = Field(
        ...,
        description="Pass this ID to the Razorpay checkout SDK on the client.",
    )
    short_url: Optional[str] = Field(
        default=None,
        description="Razorpay-hosted payment link (optional).",
    )


class SubscriptionStatusResponse(BaseModel):
    """Lightweight status check response."""
    success: bool = True
    is_premium: bool
    subscription: Optional[SubscriptionResponse] = None
    message: str = ""


class SubscriptionCancelResponse(BaseModel):
    """Returned after successful cancellation."""
    success: bool = True
    message: str = "Subscription cancelled successfully."
    subscription: SubscriptionResponse


# =============================================================================
#  Webhook Schemas
# =============================================================================

class RazorpayWebhookPaymentEntity(BaseModel):
    """Minimal fields from the Razorpay payment entity."""
    id: Optional[str] = None
    amount: Optional[int] = None
    currency: Optional[str] = None
    status: Optional[str] = None

    model_config = {"extra": "allow"}


class RazorpayWebhookSubscriptionEntity(BaseModel):
    """Minimal fields from the Razorpay subscription entity."""
    id: str
    plan_id: Optional[str] = None
    status: Optional[str] = None
    current_start: Optional[int] = None
    current_end: Optional[int] = None

    model_config = {"extra": "allow"}


class RazorpayWebhookPayload(BaseModel):
    """
    Top-level Razorpay webhook payload.

    The raw body is used for signature verification, so this model is
    only used *after* the signature has been validated.
    """
    event: str = Field(..., description="e.g. 'subscription.activated'")
    payload: dict = Field(
        default_factory=dict,
        description="Event-specific payload from Razorpay.",
    )
    account_id: Optional[str] = None
    contains: Optional[list[str]] = None

    model_config = {"extra": "allow"}
