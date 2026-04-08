"""
NutriSnap Food Logging Service
================================
Core business logic for recording meals, deleting logs, and aggregating daily macros.
"""

import logging
from datetime import date, datetime, timezone

from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.food import Food
from app.models.log import FoodLog, DailyNutritionSummary
from app.schemas.food_log_schema import (
    FoodLogCreate, 
    FoodLogResponse, 
    DailyLogResponse, 
    DailyTotals
)
from app.core.exceptions import ResourceNotFoundError, AuthorizationError

logger = logging.getLogger(__name__)


# =============================================================================
#  Log Creation
# =============================================================================

def create_food_log(db: Session, user_id: int, payload: FoodLogCreate) -> FoodLogResponse:
    """
    Records a new food log and updates the user's daily summary.
    Snapshots macros to prevent retroactive changes if the food catalog updates.
    """
    # 1. Fetch Food Data
    food = db.query(Food).filter(Food.id == payload.food_id).first()
    if not food:
        raise ResourceNotFoundError("Food item")

    # 2. Snapshot Macros
    calories = food.calories * payload.servings
    protein = food.protein_g * payload.servings
    carbs = food.carbs_g * payload.servings
    fat = food.fat_g * payload.servings

    # 3. Determine Date
    consumed_at = payload.consumed_at or datetime.now(timezone.utc)
    date_logged = consumed_at.date()

    # 4. Create Log Entry
    new_log = FoodLog(
        user_id=user_id,
        food_id=food.id,
        meal_type=payload.meal_type,
        consumed_at=consumed_at,
        date_logged=date_logged,
        servings=payload.servings,
        calories_logged=calories,
        protein_logged=protein,
        carbs_logged=carbs,
        fat_logged=fat,
    )
    db.add(new_log)
    
    # 5. Upsert Daily Summary
    _upsert_daily_summary(
        db=db, 
        user_id=user_id, 
        log_date=date_logged, 
        calories=calories, 
        protein=protein, 
        carbs=carbs, 
        fat=fat
    )

    db.commit()
    db.refresh(new_log)
    
    logger.info(f"User {user_id} logged food_id {food.id} for {date_logged}")

    return FoodLogResponse.model_validate(new_log)


# =============================================================================
#  Retrieve Daily Logs
# =============================================================================

def get_daily_logs(db: Session, user_id: int, target_date: date) -> DailyLogResponse:
    """Retrieves all logs and the pre-aggregated summary for a specific day."""
    
    # 1. Fetch Summary
    summary = db.query(DailyNutritionSummary).filter(
        DailyNutritionSummary.user_id == user_id,
        DailyNutritionSummary.date_logged == target_date
    ).first()

    # 2. Fetch Logs
    logs = db.query(FoodLog).filter(
        FoodLog.user_id == user_id,
        FoodLog.date_logged == target_date
    ).order_by(FoodLog.consumed_at.desc()).all()

    # 3. Format Response
    if summary:
        totals = DailyTotals(
            total_calories=summary.total_calories,
            total_protein=summary.total_protein,
            total_carbs=summary.total_carbs,
            total_fat=summary.total_fat,
            goal_calories=summary.goal_calories,
            log_count=len(logs)
        )
    else:
        totals = DailyTotals(
            total_calories=0,
            total_protein=0,
            total_carbs=0,
            total_fat=0,
            goal_calories=None,
            log_count=0
        )

    log_responses = [FoodLogResponse.model_validate(log) for log in logs]
    
    return DailyLogResponse(
        date=target_date,
        logs=log_responses,
        totals=totals
    )


# =============================================================================
#  Log Deletion
# =============================================================================

def delete_food_log(db: Session, user_id: int, log_id: int) -> None:
    """Deletes a log and decrements the macros from the daily summary."""
    log = db.query(FoodLog).filter(FoodLog.id == log_id).first()
    if not log:
        raise ResourceNotFoundError("Food log")
        
    if log.user_id != user_id:
        raise AuthorizationError("You do not have permission to delete this log.")
        
    # Subtract from summary (by passing negative values)
    _upsert_daily_summary(
        db=db,
        user_id=user_id,
        log_date=log.date_logged,
        calories=-log.calories_logged,
        protein=-log.protein_logged,
        carbs=-log.carbs_logged,
        fat=-log.fat_logged
    )
    
    db.delete(log)
    db.commit()
    logger.info(f"User {user_id} deleted log_id {log_id}")


# =============================================================================
#  Internal Helpers
# =============================================================================

def _upsert_daily_summary(
    db: Session, 
    user_id: int, 
    log_date: date, 
    calories: float, 
    protein: float, 
    carbs: float, 
    fat: float
) -> None:
    """Updates the summary row for the day, or creates it if it doesn't exist."""
    summary = db.query(DailyNutritionSummary).filter(
        DailyNutritionSummary.user_id == user_id,
        DailyNutritionSummary.date_logged == log_date
    ).first()

    if summary:
        # Prevent negative values due to floating point rounding on deletes
        summary.total_calories = max(0.0, summary.total_calories + calories)
        summary.total_protein = max(0.0, summary.total_protein + protein)
        summary.total_carbs = max(0.0, summary.total_carbs + carbs)
        summary.total_fat = max(0.0, summary.total_fat + fat)
    else:
        # A deletion should never trigger a creation, but just in case
        if calories > 0:
            summary = DailyNutritionSummary(
                user_id=user_id,
                date_logged=log_date,
                total_calories=calories,
                total_protein=protein,
                total_carbs=carbs,
                total_fat=fat
            )
            db.add(summary)
