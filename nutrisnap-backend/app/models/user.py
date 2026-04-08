"""
NutriSnap User Model
=====================
SQLAlchemy ORM model for the `users` table.
Handles user identity, credentials, and profile information.
"""

import enum
from datetime import datetime, timezone

from sqlalchemy import (
    Integer, String, Boolean, DateTime, Enum, Index
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class UserRole(str, enum.Enum):
    """User role enumeration for RBAC."""
    USER = "user"
    ADMIN = "admin"


class User(Base):
    """
    Core user entity.
    
    Security Notes:
      - `hashed_password` stores bcrypt hash, never plaintext.
      - `is_active` enables soft account deactivation without data loss.
      - `is_verified` tracks email verification status.
    """
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    
    # Account status
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="userrole", create_constraint=True, native_enum=False),
        default=UserRole.USER,
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships (defined in related models via back_populates)
    logs = relationship(
        "FoodLog", back_populates="user", cascade="all, delete-orphan"
    )
    summaries = relationship(
        "DailyNutritionSummary", back_populates="user", cascade="all, delete-orphan"
    )
    weight_history = relationship(
        "UserWeightHistory", back_populates="user", cascade="all, delete-orphan"
    )
    subscription = relationship(
        "Subscription", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )

    # Composite indexes
    __table_args__ = (
        Index("ix_users_email_active", "email", "is_active"),
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email='{self.email}', role={self.role.value})>"
