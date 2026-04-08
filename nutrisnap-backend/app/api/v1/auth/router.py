"""
NutriSnap Authentication Router
==================================
REST API endpoints for user authentication.

All endpoints delegate to auth_service — NO business logic lives here.

Endpoints:
    POST /auth/signup    — Register a new user account
    POST /auth/login     — Authenticate with email/password
    POST /auth/refresh   — Exchange refresh token for new token pair
    POST /auth/logout    — Revoke refresh token(s)
    GET  /auth/me        — Get authenticated user's profile
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.api.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.user_schema import (
    UserCreate,
    UserLogin,
    UserResponse,
    TokenPair,
    RefreshTokenRequest,
    LogoutRequest,
    MessageResponse,
    AuthResponse,
)
from app.services import auth_service


router = APIRouter(prefix="/auth", tags=["Authentication"])


# =============================================================================
#  POST /auth/signup
# =============================================================================

@router.post(
    "/signup",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description=(
        "Creates a new user account with bcrypt-hashed password. "
        "Returns the user profile and a JWT token pair (access + refresh). "
        "Password must meet the security policy: 8+ chars, uppercase, "
        "lowercase, digit, and special character."
    ),
    responses={
        201: {"description": "Account created successfully."},
        409: {"description": "Email already registered."},
        422: {"description": "Validation error or weak password."},
    },
)
def signup(
    payload: UserCreate,
    db: Session = Depends(get_db),
) -> AuthResponse:
    return auth_service.signup(db=db, payload=payload)


# =============================================================================
#  POST /auth/login
# =============================================================================

@router.post(
    "/login",
    response_model=AuthResponse,
    status_code=status.HTTP_200_OK,
    summary="Log in with email and password",
    description=(
        "Authenticates the user and returns a JWT token pair. "
        "Uses a generic error message for both 'email not found' and "
        "'wrong password' to prevent user enumeration attacks."
    ),
    responses={
        200: {"description": "Login successful."},
        401: {"description": "Invalid credentials or deactivated account."},
    },
)
def login(
    payload: UserLogin,
    db: Session = Depends(get_db),
) -> AuthResponse:
    return auth_service.login(
        db=db,
        email=payload.email,
        password=payload.password,
    )


# =============================================================================
#  POST /auth/refresh
# =============================================================================

@router.post(
    "/refresh",
    response_model=TokenPair,
    status_code=status.HTTP_200_OK,
    summary="Refresh the access token",
    description=(
        "Exchanges a valid refresh token for a new access + refresh token pair. "
        "Implements refresh token rotation: the old refresh token is immediately "
        "revoked and cannot be reused. This prevents replay attacks."
    ),
    responses={
        200: {"description": "Tokens refreshed successfully."},
        401: {"description": "Invalid, expired, or revoked refresh token."},
    },
)
def refresh(
    payload: RefreshTokenRequest,
    db: Session = Depends(get_db),
) -> TokenPair:
    return auth_service.refresh_tokens(
        db=db,
        refresh_token_str=payload.refresh_token,
    )


# =============================================================================
#  POST /auth/logout
# =============================================================================

@router.post(
    "/logout",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Log out (revoke refresh token)",
    description=(
        "Revokes the provided refresh token so it can no longer be used. "
        "Optionally pass `logout_all_devices: true` to revoke ALL active "
        "sessions for the user across every device."
    ),
    responses={
        200: {"description": "Logged out successfully."},
        401: {"description": "Invalid refresh token."},
    },
)
def logout(payload: LogoutRequest) -> MessageResponse:
    auth_service.logout(
        refresh_token_str=payload.refresh_token,
        logout_all_devices=payload.logout_all_devices,
    )
    return MessageResponse(
        message=(
            "All sessions revoked successfully."
            if payload.logout_all_devices
            else "Logged out successfully."
        )
    )


# =============================================================================
#  GET /auth/me
# =============================================================================

@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current user profile",
    description="Returns the authenticated user's profile data.",
    responses={
        200: {"description": "User profile."},
        401: {"description": "Not authenticated."},
    },
)
def get_me(
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    return UserResponse.model_validate(current_user)
