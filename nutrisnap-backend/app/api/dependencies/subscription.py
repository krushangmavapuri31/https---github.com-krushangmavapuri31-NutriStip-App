"""
NutriSnap Premium Access Dependency
======================================
FastAPI dependency for gating endpoints behind an active subscription.

Usage in routers:
    @router.get("/premium-feature")
    def premium_feature(
        current_user: User = Depends(require_premium),
    ):
        ...
"""

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.api.dependencies.auth import get_current_user
from app.core.exceptions import AuthorizationError
from app.models.user import User
from app.services import subscription_service


def require_premium(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> User:
    """
    Dependency that checks whether the authenticated user has an active
    premium subscription.  Raises 403 if the user is on the free tier.
    """
    status = subscription_service.check_user_subscription(
        db=db, user_id=current_user.id
    )
    if not status.is_premium:
        raise AuthorizationError(
            "This feature requires an active Premium subscription. "
            "Please upgrade your plan."
        )
    return current_user
