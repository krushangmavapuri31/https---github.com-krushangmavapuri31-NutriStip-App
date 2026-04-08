"""
NutriSnap Security Utilities
==============================
Production-grade password hashing (bcrypt) and JWT token management.

Security Design:
- bcrypt with automatic salt generation and configurable rounds
- JWTs with short-lived access tokens + long-lived refresh tokens
- Refresh tokens carry a unique JTI for server-side revocation
- Constant-time password comparison to prevent timing attacks
"""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings


# =============================================================================
#  Password Hashing
# =============================================================================

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12,  # ~250ms per hash on modern hardware
)


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password using bcrypt with automatic salt."""
    return pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plaintext password against a bcrypt hash.
    Uses constant-time comparison to prevent timing attacks.
    """
    return pwd_context.verify(plain_password, hashed_password)


# =============================================================================
#  Password Strength Validation
# =============================================================================

def validate_password_strength(password: str) -> list[str]:
    """
    Validate password against the configured security policy.
    Returns a list of violation messages (empty = valid).
    """
    errors: list[str] = []

    if len(password) < settings.PASSWORD_MIN_LENGTH:
        errors.append(
            f"Password must be at least {settings.PASSWORD_MIN_LENGTH} characters long."
        )
    if settings.PASSWORD_REQUIRE_UPPERCASE and not any(c.isupper() for c in password):
        errors.append("Password must contain at least one uppercase letter.")
    if settings.PASSWORD_REQUIRE_LOWERCASE and not any(c.islower() for c in password):
        errors.append("Password must contain at least one lowercase letter.")
    if settings.PASSWORD_REQUIRE_DIGIT and not any(c.isdigit() for c in password):
        errors.append("Password must contain at least one digit.")
    if settings.PASSWORD_REQUIRE_SPECIAL:
        special_chars = set("!@#$%^&*()-_=+[]{}|;:'\",.<>?/`~")
        if not any(c in special_chars for c in password):
            errors.append("Password must contain at least one special character.")

    return errors


# =============================================================================
#  JWT Token Generation & Verification
# =============================================================================

def create_access_token(
    subject: str | int,
    extra_claims: Optional[dict] = None,
    expires_delta: Optional[timedelta] = None,
) -> str:
    """
    Create a short-lived JWT access token.

    Args:
        subject: The user ID or email to encode as the `sub` claim.
        extra_claims: Optional dict of additional claims (e.g. role).
        expires_delta: Custom expiry duration (defaults to config).

    Returns:
        Encoded JWT string.
    """
    now = datetime.now(timezone.utc)
    expire = now + (
        expires_delta
        or timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    payload = {
        "sub": str(subject),
        "iat": now,
        "exp": expire,
        "type": "access",
    }
    if extra_claims:
        payload.update(extra_claims)

    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )


def create_refresh_token(
    subject: str | int,
    expires_delta: Optional[timedelta] = None,
) -> tuple[str, str]:
    """
    Create a long-lived JWT refresh token with a unique JTI for revocation.

    Returns:
        Tuple of (encoded_token, jti_string).
    """
    now = datetime.now(timezone.utc)
    expire = now + (
        expires_delta
        or timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)
    )
    jti = str(uuid.uuid4())

    payload = {
        "sub": str(subject),
        "iat": now,
        "exp": expire,
        "type": "refresh",
        "jti": jti,
    }

    token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )
    return token, jti


def decode_token(token: str) -> dict:
    """
    Decode and validate a JWT token.

    Raises:
        JWTError: If the token is expired, malformed, or invalid.
    """
    return jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM],
    )
