"""
NutriSnap Food Logging Schemas
================================
Pydantic models for food logging requests and responses.
"""

from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, Field

from app.models.log import MealType
from app.schemas.food_schema import FoodResponse


# =============================================================================
#  Log Creation
# =============================================================================

class FoodLogCreate(BaseModel):
    """Request payload for logging a food."""
    food_id: int = Field(..., description="ID of the food item to log.")
    meal_type: MealType = Field(..., description="Classification of the meal.")
    servings: float = Field(1.0, gt=0, description="Serving multiplier.")
    consumed_at: Optional[datetime] = Field(
        None, description="Optional custom timestamp (defaults to now)."
    )


# =============================================================================
#  Log Response
# =============================================================================

class FoodLogResponse(BaseModel):
    """A single food log response."""
    id: int
    user_id: int
    food_id: Optional[int]
    meal_type: MealType
    
    consumed_at: datetime
    date_logged: date
    
    servings: float
    
    # Snapshotted totals for this entry
    calories_logged: float
    protein_logged: float
    carbs_logged: float
    fat_logged: float
    
    # Nested food data (optional for cases where food was deleted or just an empty item)
    food: Optional[FoodResponse] = None

    model_config = {"from_attributes": True}


# =============================================================================
#  Daily Summary Responses
# =============================================================================

class DailyTotals(BaseModel):
    """Summary statistics for a day."""
    total_calories: float
    total_protein: float
    total_carbs: float
    total_fat: float
    goal_calories: Optional[float] = None
    log_count: int


class DailyLogResponse(BaseModel):
    """Complete summary of a day's logging activity."""
    date: date
    logs: List[FoodLogResponse]
    totals: DailyTotals
