"""
NutriSnap Food Schemas
======================
Pydantic models for request/response validation on food search endpoints.
"""

from typing import Optional, List
from pydantic import BaseModel, Field

# =============================================================================
#  Food Schemas
# =============================================================================

class FoodResponse(BaseModel):
    """Public food item response."""
    id: int
    name: str
    brand: Optional[str] = None
    
    # Macros per serving
    serving_size_g: float
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    
    fiber_g: float
    sodium_mg: float
    
    is_verified: bool

    model_config = {"from_attributes": True}


class FoodSearchResponse(BaseModel):
    """Paginated response for food search."""
    results: List[FoodResponse]
    total: int
    page: int
    page_size: int
