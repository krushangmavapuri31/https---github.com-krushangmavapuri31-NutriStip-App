"""
NutriSnap Food Logging Router
===============================
Endpoints for recording food consumption and retrieving summaries.
"""

from datetime import date as date_type, datetime, timezone
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.api.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.food_log_schema import FoodLogCreate, FoodLogResponse, DailyLogResponse
from app.schemas.user_schema import MessageResponse
from app.services import food_log_service

router = APIRouter(prefix="/food-logs", tags=["Food Logging"])


# =============================================================================
#  POST /food-logs
# =============================================================================

@router.post(
    "",
    response_model=FoodLogResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Log a food entry",
    description="Records a food consumption event and updates daily macro summaries.",
)
def create_food_log(
    payload: FoodLogCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FoodLogResponse:
    return food_log_service.create_food_log(
        db=db,
        user_id=current_user.id,
        payload=payload
    )


# =============================================================================
#  GET /food-logs/today
# =============================================================================

@router.get(
    "/today",
    response_model=DailyLogResponse,
    status_code=status.HTTP_200_OK,
    summary="Get today's logs",
    description="Retrieves all logs and the pre-aggregated summary for today.",
)
def get_today_logs(
    target_date: date_type | None = Query(None, description="Optional specific date (defaults to UTC today)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DailyLogResponse:
    
    date_to_query = target_date or datetime.now(timezone.utc).date()
    
    return food_log_service.get_daily_logs(
        db=db, 
        user_id=current_user.id, 
        target_date=date_to_query
    )


# =============================================================================
#  DELETE /food-logs/{log_id}
# =============================================================================

@router.delete(
    "/{log_id}",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Delete a logged food",
    description="Deletes a food log entry and rolls back its daily macros.",
)
def delete_food_log(
    log_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> MessageResponse:
    food_log_service.delete_food_log(
        db=db,
        user_id=current_user.id,
        log_id=log_id
    )
    return MessageResponse(message="Food log deleted successfully.")
