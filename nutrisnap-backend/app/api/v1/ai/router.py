"""
NutriSnap AI Router
====================
Endpoints for AI-powered features: diet coaching, meal suggestions, and more.

Endpoints:
  POST /ai/diet-coach  — Full diet coaching analysis
  GET  /ai/health       — AI subsystem health check
"""

import time
import logging

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.api.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.diet_coach_schema import DietCoachRequest, DietCoachResponse
from app.services import diet_coach_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai", tags=["AI Diet Coach"])


# =============================================================================
#  POST /ai/diet-coach
# =============================================================================

@router.post(
    "/diet-coach",
    response_model=DietCoachResponse,
    status_code=status.HTTP_200_OK,
    summary="AI Diet Coach",
    description=(
        "Analyzes the authenticated user's food logs, daily calorie trends, "
        "and nutrition patterns. Returns personalized meal suggestions, "
        "macro adjustment recommendations, and actionable insights powered "
        "by Google Gemini.\n\n"
        "**Features:**\n"
        "- 📊 **Food log analysis** — patterns and concerns from recent meals\n"
        "- 🔥 **Daily calorie breakdown** — day-by-day macro tracking\n"
        "- 🍽️ **Meal suggestions** — culturally relevant, goal-aligned Indian meals\n"
        "- ⚙️ **Macro adjustments** — data-driven nutrient recommendations\n"
        "- 💪 **Motivational coaching** — personalised encouragement\n\n"
        "Responses are cached for 5 minutes per user per request signature."
    ),
    responses={
        200: {
            "description": "Coaching analysis completed successfully.",
            "content": {
                "application/json": {
                    "example": {
                        "summary": "You've been consistent with breakfast...",
                        "overall_score": 72,
                        "daily_analysis": [],
                        "calorie_trend": "stable over the week",
                        "meal_suggestions": [
                            {
                                "meal_name": "Paneer Tikka Wrap",
                                "meal_type": "lunch",
                                "description": "High-protein Indian wrap",
                                "estimated_macros": {
                                    "calories": 420,
                                    "protein_g": 28,
                                    "carbs_g": 35,
                                    "fat_g": 18,
                                    "fiber_g": 4,
                                },
                                "ingredients": ["paneer", "whole wheat roti", "mint chutney"],
                                "preparation_tip": "Use low-fat paneer for fewer calories.",
                            }
                        ],
                        "macro_adjustments": [],
                        "insights": [],
                        "coaching_message": "Great job tracking consistently!",
                        "analysis_period_days": 7,
                        "model_used": "gemini-2.0-flash",
                    }
                }
            },
        },
        401: {"description": "Not authenticated."},
        422: {"description": "Validation error or content blocked by AI."},
        502: {"description": "AI service temporarily unavailable."},
    },
)
def diet_coach(
    payload: DietCoachRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DietCoachResponse:
    """
    **AI Diet Coach** — combines user history, nutrition database,
    and LLM reasoning to provide personalised coaching.
    """
    start_time = time.time()

    logger.info(
        f"Diet coach request: user_id={current_user.id}, "
        f"goal={payload.goal.value}, days={payload.history_days}"
    )

    response = diet_coach_service.get_diet_coaching(
        db=db,
        user=current_user,
        payload=payload,
    )

    elapsed_ms = round((time.time() - start_time) * 1000, 1)
    logger.info(
        f"Diet coach response: user_id={current_user.id}, "
        f"score={response.overall_score}, "
        f"suggestions={len(response.meal_suggestions)}, "
        f"elapsed={elapsed_ms}ms"
    )

    return response


# =============================================================================
#  GET /ai/health — AI Subsystem Health Check
# =============================================================================

@router.get(
    "/health",
    status_code=status.HTTP_200_OK,
    summary="AI Health Check",
    description="Verifies that the AI subsystem (Gemini API key, model) is configured.",
    responses={
        200: {"description": "AI subsystem is operational."},
    },
)
def ai_health_check() -> dict:
    """Returns configuration status of the AI subsystem."""
    from app.core.config import settings

    has_key = bool(settings.GOOGLE_GEMINI_API_KEY and settings.GOOGLE_GEMINI_API_KEY != "your_gemini_api_key_here")

    return {
        "status": "operational" if has_key else "unconfigured",
        "model": "gemini-2.0-flash",
        "api_key_configured": has_key,
    }
