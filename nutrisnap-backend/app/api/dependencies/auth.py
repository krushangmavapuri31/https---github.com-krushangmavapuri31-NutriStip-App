"""
NutriSnap Authentication Dependencies
========================================
FastAPI dependency injection for securing endpoints.

Usage in routers:
    @router.get("/protected")
    def protected_route(current_user: User = Depends(get_current_user)):
        ...

    @router.get("/admin-only")
    def admin_route(current_user: User = Depends(require_admin)):
        ...
"""

from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.security import decode_token
from app.core.exceptions import AuthenticationError, AuthorizationError
from app.db.database import get_db
from app.models.user import User, UserRole


# HTTPBearer extracts "Authorization: Bearer <token>" automatically
bearer_scheme = HTTPBearer(
    scheme_name="JWT",
    description="Provide a valid JWT access token.",
    auto_error=False,
)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    FastAPI dependency that extracts and validates the JWT access token,
    then returns the authenticated User ORM object.

    Raises:
        AuthenticationError: If the token is missing, invalid, or the user
                             is not found / deactivated.
    """
    if credentials is None:
        raise AuthenticationError("Authorization header is missing.")

    token = credentials.credentials

    try:
        payload = decode_token(token)
    except JWTError:
        raise AuthenticationError("Invalid or expired access token.")

    # Ensure it's an access token, not a refresh token
    if payload.get("type") != "access":
        raise AuthenticationError("Invalid token type. Expected access token.")

    user_id = payload.get("sub")
    if user_id is None:
        raise AuthenticationError("Malformed token: missing subject.")

    user = db.query(User).filter(User.id == int(user_id)).first()

    if user is None:
        raise AuthenticationError("User no longer exists.")

    if not user.is_active:
        raise AuthenticationError("Account has been deactivated.")

    return user


def get_current_active_verified_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Dependency that requires user to be both active AND email-verified.
    Use for sensitive operations like profile changes or payments.
    """
    if not current_user.is_verified:
        raise AuthenticationError("Please verify your email before performing this action.")
    return current_user


def require_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Dependency that restricts access to admin-role users only.
    
    Raises:
        AuthorizationError: If the user does not have admin role.
    """
    if current_user.role != UserRole.ADMIN:
        raise AuthorizationError("Admin privileges required.")
    return current_user
