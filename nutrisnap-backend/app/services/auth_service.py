"""
NutriSnap Authentication Service
==================================
Core business logic for user authentication.

This service is the ONLY place that:
  - Creates users (with hashed passwords)
  - Issues JWT token pairs
  - Validates credentials
  - Handles refresh token rotation
  - Manages token revocation

Routers MUST delegate all auth logic here — no crypto or DB queries in routers.
"""

import logging
from datetime import datetime, timezone

from jose import JWTError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import (
    hash_password,
    verify_password,
    validate_password_strength,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.core.exceptions import (
    AuthenticationError,
    DuplicateResourceError,
    PasswordValidationError,
    ResourceNotFoundError,
    TokenRevokedError,
)
from app.models.user import User
from app.schemas.user_schema import (
    UserCreate,
    UserResponse,
    TokenPair,
    AuthResponse,
)
from app.db.redis import TokenBlacklist, ActiveRefreshTokenStore


logger = logging.getLogger(__name__)


# =============================================================================
#  User Registration
# =============================================================================

def signup(db: Session, payload: UserCreate) -> AuthResponse:
    """
    Register a new user account.

    Flow:
      1. Validate password strength (defense-in-depth beyond Pydantic).
      2. Check for duplicate email.
      3. Hash password with bcrypt.
      4. Create user row.
      5. Issue JWT token pair.

    Args:
        db: SQLAlchemy session.
        payload: Validated registration data.

    Returns:
        AuthResponse with user profile and token pair.

    Raises:
        PasswordValidationError: If password fails security policy.
        DuplicateResourceError: If email is already registered.
    """
    # 1. Defense-in-depth password validation
    violations = validate_password_strength(payload.password)
    if violations:
        raise PasswordValidationError(violations)

    # 2. Check duplicate
    existing_user = db.query(User).filter(User.email == payload.email).first()
    if existing_user:
        raise DuplicateResourceError("An account with this email")

    # 3. Hash password
    hashed = hash_password(payload.password)

    # 4. Create user
    new_user = User(
        email=payload.email,
        hashed_password=hashed,
        full_name=payload.full_name,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    logger.info(f"New user registered: id={new_user.id}, email={new_user.email}")

    # 5. Issue tokens
    tokens = _issue_token_pair(new_user)

    return AuthResponse(
        message="Account created successfully.",
        user=UserResponse.model_validate(new_user),
        tokens=tokens,
    )


# =============================================================================
#  User Login
# =============================================================================

def login(db: Session, email: str, password: str) -> AuthResponse:
    """
    Authenticate a user with email and password.

    Security:
      - Returns generic error for both "user not found" and "wrong password"
        to prevent user enumeration.
      - Checks `is_active` to block deactivated accounts.

    Args:
        db: SQLAlchemy session.
        email: User's email address.
        password: Plaintext password to verify.

    Returns:
        AuthResponse with user profile and token pair.

    Raises:
        AuthenticationError: On invalid credentials or deactivated account.
    """
    user = db.query(User).filter(User.email == email).first()

    # Generic error to prevent user enumeration
    if not user or not verify_password(password, user.hashed_password):
        raise AuthenticationError("Invalid email or password.")

    if not user.is_active:
        raise AuthenticationError(
            "This account has been deactivated. Please contact support."
        )

    logger.info(f"User logged in: id={user.id}")

    tokens = _issue_token_pair(user)

    return AuthResponse(
        message="Login successful.",
        user=UserResponse.model_validate(user),
        tokens=tokens,
    )


# =============================================================================
#  Token Refresh (Rotation)
# =============================================================================

def refresh_tokens(db: Session, refresh_token_str: str) -> TokenPair:
    """
    Exchange a valid refresh token for a new token pair.

    Implements refresh token rotation:
      1. Decode and validate the refresh token.
      2. Check if the JTI has been revoked (Redis blacklist).
      3. Revoke the old refresh token.
      4. Issue a fresh token pair.

    This prevents replay attacks — each refresh token is single-use.

    Args:
        db: SQLAlchemy session.
        refresh_token_str: The refresh JWT to exchange.

    Returns:
        New TokenPair.

    Raises:
        AuthenticationError: If the token is invalid or expired.
        TokenRevokedError: If the token was already used/revoked.
    """
    try:
        payload = decode_token(refresh_token_str)
    except JWTError:
        raise AuthenticationError("Invalid or expired refresh token.")

    # Verify it's actually a refresh token
    if payload.get("type") != "refresh":
        raise AuthenticationError("Invalid token type.")

    jti = payload.get("jti")
    user_id = payload.get("sub")

    if not jti or not user_id:
        raise AuthenticationError("Malformed refresh token.")

    # Check revocation
    if TokenBlacklist.is_revoked(jti):
        logger.warning(f"Revoked refresh token reuse attempt: user_id={user_id}, jti={jti}")
        raise TokenRevokedError()

    # Verify user still exists and is active
    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user or not user.is_active:
        raise AuthenticationError("User account is no longer valid.")

    # Revoke the old token (single-use rotation)
    exp_timestamp = payload.get("exp", 0)
    remaining_ttl = max(int(exp_timestamp - datetime.now(timezone.utc).timestamp()), 1)
    TokenBlacklist.revoke(jti, remaining_ttl)
    ActiveRefreshTokenStore.remove(user.id, jti)

    logger.info(f"Token refreshed for user_id={user.id}")

    return _issue_token_pair(user)


# =============================================================================
#  Logout
# =============================================================================

def logout(
    refresh_token_str: str,
    logout_all_devices: bool = False,
) -> None:
    """
    Revoke refresh token(s) to log the user out.

    Args:
        refresh_token_str: The refresh token to revoke.
        logout_all_devices: If True, revokes ALL active sessions for the user.

    Raises:
        AuthenticationError: If the token is invalid.
    """
    try:
        payload = decode_token(refresh_token_str)
    except JWTError:
        raise AuthenticationError("Invalid refresh token.")

    jti = payload.get("jti")
    user_id = payload.get("sub")
    exp_timestamp = payload.get("exp", 0)
    remaining_ttl = max(int(exp_timestamp - datetime.now(timezone.utc).timestamp()), 1)

    if logout_all_devices and user_id:
        # Revoke all active refresh tokens
        all_jtis = ActiveRefreshTokenStore.revoke_all(int(user_id))
        for active_jti in all_jtis:
            TokenBlacklist.revoke(active_jti, remaining_ttl)
        logger.info(f"All sessions revoked for user_id={user_id} ({len(all_jtis)} tokens)")
    elif jti:
        # Revoke single token
        TokenBlacklist.revoke(jti, remaining_ttl)
        if user_id:
            ActiveRefreshTokenStore.remove(int(user_id), jti)
        logger.info(f"Single session revoked: user_id={user_id}, jti={jti}")


# =============================================================================
#  Get User by ID
# =============================================================================

def get_user_by_id(db: Session, user_id: int) -> User:
    """
    Retrieve a user by their ID.

    Raises:
        ResourceNotFoundError: If user does not exist.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise ResourceNotFoundError("User")
    return user


# =============================================================================
#  Internal Helpers
# =============================================================================

def _issue_token_pair(user: User) -> TokenPair:
    """
    Generate a fresh access + refresh token pair for a user.
    Registers the refresh token JTI in Redis for session tracking.
    """
    access_token = create_access_token(
        subject=user.id,
        extra_claims={"role": user.role.value, "email": user.email},
    )

    refresh_token, jti = create_refresh_token(subject=user.id)

    # Track active refresh token in Redis
    refresh_ttl_seconds = settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS * 86400
    ActiveRefreshTokenStore.add(user.id, jti, refresh_ttl_seconds)

    return TokenPair(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )
