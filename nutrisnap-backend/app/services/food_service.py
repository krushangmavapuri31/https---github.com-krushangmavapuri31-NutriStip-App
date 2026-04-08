"""
NutriSnap Food Service
======================
Core business logic for food master catalog searches and lookups.
Integrates PostgreSQL for persistent reads and Redis for fast caching.
"""

import logging
import json
import hashlib
from typing import Optional

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models.food import Food
from app.schemas.food_schema import FoodResponse, FoodSearchResponse
from app.core.exceptions import ResourceNotFoundError
from app.db.redis import FoodCache

logger = logging.getLogger(__name__)


# =============================================================================
#  Get Food By ID
# =============================================================================

def get_food_by_id(db: Session, food_id: int) -> FoodResponse:
    """
    Retrieve a specific food item by its ID.
    Checks Redis cache first, falls back to DB on miss, then caches.
    """
    # 1. Attempt Cache Read
    cached_data = FoodCache.get_item(food_id)
    if cached_data:
        try:
            return FoodResponse.model_validate_json(cached_data)
        except Exception as e:
            logger.warning(f"Failed to parse cached food {food_id}: {e}")

    # 2. Database Lookup
    food = db.query(Food).filter(Food.id == food_id).first()
    if not food:
        raise ResourceNotFoundError("Food item")

    response = FoodResponse.model_validate(food)

    # 3. Cache Write (1 hour TTL)
    try:
        FoodCache.set_item(food_id, response.model_dump_json())
    except Exception as e:
        logger.error(f"Failed to cache food {food_id}: {e}")

    return response


# =============================================================================
#  Search Foods
# =============================================================================

def search_foods(
    db: Session, 
    query: str, 
    page: int = 1, 
    page_size: int = 20, 
    verified_only: bool = False
) -> FoodSearchResponse:
    """
    Search foods by name or brand using ILIKE for partial matching.
    Results are cached in Redis to prevent hammering DB on common queries.
    """
    query_str = query.strip()
    if not query_str:
        return FoodSearchResponse(results=[], total=0, page=page, page_size=page_size)

    # 1. Generate Cache Key (hash of query + pagination + filter params)
    cache_key_base = f"{query_str.lower()}:{page}:{page_size}:{verified_only}"
    query_hash = hashlib.md5(cache_key_base.encode()).hexdigest()

    # 2. Attempt Cache Read
    cached_data = FoodCache.get_search(query_hash)
    if cached_data:
        try:
            return FoodSearchResponse.model_validate_json(cached_data)
        except Exception as e:
            logger.warning(f"Failed to parse cached search {query_hash}: {e}")

    # 3. Database Query
    offset = (page - 1) * page_size
    search_term = f"%%{query_str}%%"
    
    base_query = db.query(Food).filter(
        or_(
            Food.name.ilike(search_term),
            Food.brand.ilike(search_term)
        )
    )

    if verified_only:
        base_query = base_query.filter(Food.is_verified == True)

    total = base_query.count()
    foods = base_query.order_by(Food.name.asc()).offset(offset).limit(page_size).all()

    # 4. Format Response
    results = [FoodResponse.model_validate(f) for f in foods]
    response = FoodSearchResponse(
        results=results,
        total=total,
        page=page,
        page_size=page_size
    )

    # 5. Cache Write (5 min TTL)
    try:
        FoodCache.set_search(query_hash, response.model_dump_json())
    except Exception as e:
        logger.error(f"Failed to cache search {query_hash}: {e}")

    return response
