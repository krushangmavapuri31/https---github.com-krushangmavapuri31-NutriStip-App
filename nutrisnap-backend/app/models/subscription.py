"""
NutriSnap Subscription Model
============================
Handles user subscription tiers, Razorpay billing, and premium access.
"""

import enum
from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship

from app.models.base import Base


class SubscriptionTier(str, enum.Enum):
    """Available subscription plans."""
    FREE = "free"
    PREMIUM = "premium"
    PRO = "pro"


class Subscription(Base):
    """
    Tracks a user's active subscription tier and Razorpay billing status.
    """
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )

    tier = Column(
        Enum(SubscriptionTier, name="subscriptiontier", create_constraint=True, native_enum=False),
        default=SubscriptionTier.FREE,
        nullable=False,
    )

    # --- Razorpay integration ---
    razorpay_subscription_id = Column(String(255), unique=True, nullable=True)

    # --- Subscription lifecycle ---
    status = Column(
        String(20),
        default="pending",
        nullable=False,
        doc="One of: pending, active, cancelled, expired",
    )
    plan_type = Column(
        String(20),
        nullable=True,
        doc="Billing cycle: monthly or yearly",
    )
    start_date = Column(
        DateTime(timezone=True),
        nullable=True,
        doc="Start of the current billing period",
    )
    end_date = Column(
        DateTime(timezone=True),
        nullable=True,
        doc="End of the current billing period",
    )
    valid_until = Column(
        DateTime(timezone=True),
        nullable=True,
        doc="Premium access valid until this timestamp",
    )

    # --- Timestamps ---
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # --- Relationships ---
    user = relationship("User", back_populates="subscription")

    def __repr__(self) -> str:
        return (
            f"<Subscription(id={self.id}, user_id={self.user_id}, "
            f"tier={self.tier}, status={self.status})>"
        )
