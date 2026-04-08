"""
NutriSnap Foods Router
========================
Endpoints for searching the food catalog and looking up individual items.
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.api.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.food_schema import FoodResponse, FoodSearchResponse
from app.services import food_service

router = APIRouter(prefix="/foods", tags=["Food Catalog"])


# =============================================================================
#  GET /foods/search
# =============================================================================

@router.get(
    "/search",
    response_model=FoodSearchResponse,
    status_code=status.HTTP_200_OK,
    summary="Search foods",
    description="Search the master food catalog by name or brand prefix.",
)
def search_foods(
    q: str = Query(..., min_length=1, description="Search query string"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    verified_only: bool = Query(False, description="Filter for admin-verified items only"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FoodSearchResponse:
    return food_service.search_foods(
        db=db,
        query=q,
        page=page,
        page_size=page_size,
        verified_only=verified_only
    )


# =============================================================================
#  GET /foods/{food_id}
# =============================================================================

@router.get(
    "/{food_id}",
    response_model=FoodResponse,
    status_code=status.HTTP_200_OK,
    summary="Get food by ID",
    description="Retrieve full nutritional details for a specific food item.",
)
def get_food(
    food_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FoodResponse:
    return food_service.get_food_by_id(db=db, food_id=food_id)
