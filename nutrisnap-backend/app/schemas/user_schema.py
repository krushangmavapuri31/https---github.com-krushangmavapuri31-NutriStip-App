"""
NutriSnap Authentication Schemas
==================================
Pydantic models for request/response validation on auth endpoints.

Security Notes:
  - UserCreate enforces password policy at the schema level.
  - UserResponse explicitly excludes sensitive fields (hashed_password).
  - Token schemas document the exact shape of JWT responses.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.core.config import settings


# =============================================================================
#  User Registration
# =============================================================================

class UserCreate(BaseModel):
    """Schema for user registration requests."""

    email: EmailStr = Field(
        ...,
        description="Valid email address for the account.",
        examples=["user@example.com"],
    )
    password: str = Field(
        ...,
        min_length=settings.PASSWORD_MIN_LENGTH,
        max_length=128,
        description="Secure password meeting the strength policy.",
        examples=["MyS3cure!Pass"],
    )
    full_name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=255,
        description="User's display name.",
        examples=["Rahul Sharma"],
    )

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        """Enforce password complexity requirements at schema level."""
        errors: list[str] = []

        if settings.PASSWORD_REQUIRE_UPPERCASE and not any(c.isupper() for c in v):
            errors.append("Must contain at least one uppercase letter.")
        if settings.PASSWORD_REQUIRE_LOWERCASE and not any(c.islower() for c in v):
            errors.append("Must contain at least one lowercase letter.")
        if settings.PASSWORD_REQUIRE_DIGIT and not any(c.isdigit() for c in v):
            errors.append("Must contain at least one digit.")
        if settings.PASSWORD_REQUIRE_SPECIAL:
            special = set("!@#$%^&*()-_=+[]{}|;:'\",.<>?/`~")
            if not any(c in special for c in v):
                errors.append("Must contain at least one special character.")

        if errors:
            raise ValueError(" ".join(errors))
        return v


# =============================================================================
#  User Login
# =============================================================================

class UserLogin(BaseModel):
    """Schema for login requests."""

    email: EmailStr = Field(
        ...,
        description="Registered email address.",
        examples=["user@example.com"],
    )
    password: str = Field(
        ...,
        min_length=1,
        description="Account password.",
    )


# =============================================================================
#  User Response (Public)
# =============================================================================

class UserResponse(BaseModel):
    """
    Public user profile response.
    Explicitly strips all sensitive fields.
    """
    
    id: int
    email: str
    full_name: Optional[str] = None
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# =============================================================================
#  Token Schemas
# =============================================================================

class TokenPair(BaseModel):
    """Response schema for login/refresh — always returns both tokens."""

    access_token: str = Field(
        ..., description="Short-lived JWT access token."
    )
    refresh_token: str = Field(
        ..., description="Long-lived JWT refresh token for silent re-auth."
    )
    token_type: str = Field(
        default="bearer", description="Token type, always 'bearer'."
    )
    expires_in: int = Field(
        ...,
        description="Access token lifetime in seconds.",
    )


class RefreshTokenRequest(BaseModel):
    """Schema for refresh token rotation requests."""

    refresh_token: str = Field(
        ..., description="The refresh token to exchange for a new pair."
    )


class LogoutRequest(BaseModel):
    """Schema for logout — accepts the refresh token to revoke."""

    refresh_token: str = Field(
        ..., description="The refresh token to revoke."
    )
    logout_all_devices: bool = Field(
        default=False,
        description="If true, revokes all active sessions for the user.",
    )


# =============================================================================
#  Generic API Response Wrapper
# =============================================================================

class MessageResponse(BaseModel):
    """Generic success message response."""
    
    success: bool = True
    message: str


class AuthResponse(BaseModel):
    """Structured auth response with user + tokens."""

    success: bool = True
    message: str
    user: UserResponse
    tokens: TokenPair
