"""
NutriSnap AI Diet Coach Service
=================================
Combines user food-log history, nutrition database lookups,
and Google Gemini LLM reasoning to produce personalised diet coaching.

Pipeline:
  1. Aggregate user's food logs for the requested period
  2. Fetch nutrition metadata from the food catalog
  3. Compute daily macro summaries and trends
  4. Build a rich prompt and call Gemini
  5. Parse the structured JSON response into Pydantic models

Production Features:
  - Redis-backed response caching (5-minute TTL)
  - Exponential-backoff retry for transient Gemini failures
  - Meal-time aware suggestions (breakfast vs dinner)
  - Graceful fallback if AI is unavailable
"""

import json
import hashlib
import logging
import time
from datetime import date, datetime, timedelta, timezone
from typing import Optional

import google.generativeai as genai
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.config import settings
from app.core.exceptions import NutriSnapException
from app.models.food import Food
from app.models.log import FoodLog, DailyNutritionSummary, MealType
from app.models.user import User
from app.schemas.diet_coach_schema import (
    DietCoachRequest,
    DietCoachResponse,
    DaySummary,
    MacroBreakdown,
    MealSuggestion,
    MacroAdjustment,
    FoodLogInsight,
)

logger = logging.getLogger(__name__)

# ── Gemini client configuration ─────────────────────────────────────────────
genai.configure(api_key=settings.GOOGLE_GEMINI_API_KEY)

GEMINI_MODEL = "gemini-2.0-flash"

# ── Retry / Caching Configuration ───────────────────────────────────────────
MAX_RETRIES = 3
RETRY_BASE_DELAY_S = 1.0
CACHE_TTL_SECONDS = 300  # 5-minute response cache


# =============================================================================
#  Redis Cache Helpers
# =============================================================================

def _get_cache_key(user_id: int, payload: DietCoachRequest) -> str:
    """Generates a deterministic cache key from the request payload."""
    key_data = f"{user_id}:{payload.goal.value}:{payload.history_days}:{payload.analysis_date}:{payload.user_message}"
    digest = hashlib.md5(key_data.encode()).hexdigest()
    return f"diet_coach:response:{user_id}:{digest}"


def _get_cached_response(cache_key: str) -> Optional[dict]:
    """Attempts to retrieve a cached response from Redis."""
    try:
        import redis
        r = redis.from_url(settings.REDIS_URL, decode_responses=True)
        cached = r.get(cache_key)
        if cached:
            logger.debug(f"Cache HIT for key: {cache_key}")
            return json.loads(cached)
    except Exception as e:
        logger.warning(f"Redis cache read failed (non-fatal): {e}")
    return None


def _cache_response(cache_key: str, response_dict: dict) -> None:
    """Stores a serialized response in Redis with TTL."""
    try:
        import redis
        r = redis.from_url(settings.REDIS_URL, decode_responses=True)
        r.setex(cache_key, CACHE_TTL_SECONDS, json.dumps(response_dict, default=str))
        logger.debug(f"Cache SET for key: {cache_key}")
    except Exception as e:
        logger.warning(f"Redis cache write failed (non-fatal): {e}")


# =============================================================================
#  Public Entry Point
# =============================================================================

def get_diet_coaching(
    db: Session,
    user: User,
    payload: DietCoachRequest,
) -> DietCoachResponse:
    """
    Orchestrates the full AI diet-coaching pipeline:
      data aggregation → cache check → prompt building → LLM call → structured response.
    """
    # 0. Check cache for identical recent request
    cache_key = _get_cache_key(user.id, payload)
    cached = _get_cached_response(cache_key)
    if cached:
        try:
            return _dict_to_response(cached)
        except Exception:
            logger.warning("Cache deserialization failed — regenerating response")

    # 1. Resolve dates
    target_date = payload.analysis_date or datetime.now(timezone.utc).date()
    start_date = target_date - timedelta(days=payload.history_days - 1)

    # 2. Pull historical data
    daily_summaries = _fetch_daily_summaries(db, user.id, start_date, target_date)
    recent_logs = _fetch_recent_logs(db, user.id, start_date, target_date)
    top_foods = _fetch_top_foods(db, user.id, start_date, target_date)
    meal_distribution = _fetch_meal_distribution(db, user.id, start_date, target_date)

    # 3. Compute aggregated stats for prompt
    stats = _compute_stats(daily_summaries, payload, meal_distribution)

    # 4. Build LLM prompt
    prompt = _build_prompt(
        user=user,
        payload=payload,
        daily_summaries=daily_summaries,
        recent_logs=recent_logs,
        top_foods=top_foods,
        stats=stats,
        target_date=target_date,
    )

    # 5. Call Gemini with retries and parse
    raw_response = _call_gemini_with_retry(prompt)
    response = _parse_llm_response(
        raw_response,
        daily_summaries=daily_summaries,
        history_days=payload.history_days,
    )

    # 6. Cache the response
    try:
        _cache_response(cache_key, response.model_dump())
    except Exception:
        pass  # Non-critical

    return response


# =============================================================================
#  Data Aggregation Helpers
# =============================================================================

def _fetch_daily_summaries(
    db: Session, user_id: int, start: date, end: date
) -> list[DailyNutritionSummary]:
    """Retrieves pre-aggregated daily summaries for the date range."""
    return (
        db.query(DailyNutritionSummary)
        .filter(
            DailyNutritionSummary.user_id == user_id,
            DailyNutritionSummary.date_logged >= start,
            DailyNutritionSummary.date_logged <= end,
        )
        .order_by(DailyNutritionSummary.date_logged.asc())
        .all()
    )


def _fetch_recent_logs(
    db: Session, user_id: int, start: date, end: date, limit: int = 50
) -> list[FoodLog]:
    """Fetches detailed food log entries for the analysis window."""
    return (
        db.query(FoodLog)
        .filter(
            FoodLog.user_id == user_id,
            FoodLog.date_logged >= start,
            FoodLog.date_logged <= end,
        )
        .order_by(FoodLog.consumed_at.desc())
        .limit(limit)
        .all()
    )


def _fetch_top_foods(
    db: Session, user_id: int, start: date, end: date, limit: int = 10
) -> list[dict]:
    """Returns the most frequently logged food items with basic nutrition."""
    results = (
        db.query(
            Food.id,
            Food.name,
            Food.calories,
            Food.protein_g,
            Food.carbs_g,
            Food.fat_g,
            func.count(FoodLog.id).label("log_count"),
        )
        .join(FoodLog, FoodLog.food_id == Food.id)
        .filter(
            FoodLog.user_id == user_id,
            FoodLog.date_logged >= start,
            FoodLog.date_logged <= end,
        )
        .group_by(Food.id, Food.name, Food.calories, Food.protein_g, Food.carbs_g, Food.fat_g)
        .order_by(func.count(FoodLog.id).desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "name": r.name,
            "calories": r.calories,
            "protein_g": r.protein_g,
            "carbs_g": r.carbs_g,
            "fat_g": r.fat_g,
            "times_logged": r.log_count,
        }
        for r in results
    ]


def _fetch_meal_distribution(
    db: Session, user_id: int, start: date, end: date
) -> dict[str, int]:
    """
    Returns a count of logs per meal_type for the given range.
    Helps the LLM understand which meals the user is skipping.
    """
    results = (
        db.query(
            FoodLog.meal_type,
            func.count(FoodLog.id).label("count"),
        )
        .filter(
            FoodLog.user_id == user_id,
            FoodLog.date_logged >= start,
            FoodLog.date_logged <= end,
        )
        .group_by(FoodLog.meal_type)
        .all()
    )
    return {
        (r.meal_type.value if isinstance(r.meal_type, MealType) else str(r.meal_type)): r.count
        for r in results
    }


# =============================================================================
#  Statistics Computation
# =============================================================================

def _compute_stats(
    summaries: list[DailyNutritionSummary],
    payload: DietCoachRequest,
    meal_distribution: dict[str, int] | None = None,
) -> dict:
    """Derives average macros and basic trend metrics from daily summaries."""
    if not summaries:
        return {
            "avg_calories": 0,
            "avg_protein": 0,
            "avg_carbs": 0,
            "avg_fat": 0,
            "days_logged": 0,
            "calorie_trend": "no data",
            "estimated_tdee": _estimate_tdee(payload),
            "meal_distribution": meal_distribution or {},
            "consistency_score": 0,
        }

    n = len(summaries)
    avg_cal = sum(s.total_calories or 0 for s in summaries) / n
    avg_pro = sum(s.total_protein or 0 for s in summaries) / n
    avg_carb = sum(s.total_carbs or 0 for s in summaries) / n
    avg_fat = sum(s.total_fat or 0 for s in summaries) / n

    # Simple trend: compare first half vs second half
    mid = n // 2 or 1
    first_half_avg = sum(s.total_calories or 0 for s in summaries[:mid]) / mid
    second_half_avg = sum(s.total_calories or 0 for s in summaries[mid:]) / max(len(summaries[mid:]), 1)

    if second_half_avg > first_half_avg * 1.05:
        trend = "increasing"
    elif second_half_avg < first_half_avg * 0.95:
        trend = "decreasing"
    else:
        trend = "stable"

    # Consistency: how many of the last N days have logs
    consistency = round((n / max(payload.history_days, 1)) * 100, 1)

    # Macro ratio analysis
    total_macro_cals = (avg_pro * 4) + (avg_carb * 4) + (avg_fat * 9)
    macro_ratios = {}
    if total_macro_cals > 0:
        macro_ratios = {
            "protein_pct": round((avg_pro * 4 / total_macro_cals) * 100, 1),
            "carbs_pct": round((avg_carb * 4 / total_macro_cals) * 100, 1),
            "fat_pct": round((avg_fat * 9 / total_macro_cals) * 100, 1),
        }

    return {
        "avg_calories": round(avg_cal, 1),
        "avg_protein": round(avg_pro, 1),
        "avg_carbs": round(avg_carb, 1),
        "avg_fat": round(avg_fat, 1),
        "days_logged": n,
        "calorie_trend": trend,
        "estimated_tdee": _estimate_tdee(payload),
        "meal_distribution": meal_distribution or {},
        "consistency_score": consistency,
        "macro_ratios": macro_ratios,
    }


def _estimate_tdee(payload: DietCoachRequest) -> Optional[float]:
    """
    Estimates Total Daily Energy Expenditure using Mifflin-St Jeor equation.
    Returns None if insufficient data.
    """
    if not payload.weight_kg or not payload.height_cm or not payload.age:
        return None

    # Mifflin-St Jeor (using a neutral formula — no gender field currently)
    bmr = 10 * payload.weight_kg + 6.25 * payload.height_cm - 5 * payload.age + 5

    activity_multipliers = {
        "sedentary": 1.2,
        "lightly_active": 1.375,
        "moderately_active": 1.55,
        "very_active": 1.725,
        "athlete": 1.9,
    }
    multiplier = activity_multipliers.get(payload.activity_level.value, 1.55)
    return round(bmr * multiplier, 0)


# =============================================================================
#  Prompt Engineering
# =============================================================================

def _build_prompt(
    user: User,
    payload: DietCoachRequest,
    daily_summaries: list[DailyNutritionSummary],
    recent_logs: list[FoodLog],
    top_foods: list[dict],
    stats: dict,
    target_date: date,
) -> str:
    """Constructs a detailed system + user prompt for the Gemini model."""

    # ── Detect current meal‐time context ──
    now_hour = datetime.now(timezone.utc).hour + 5  # Approximate IST offset
    if 5 <= now_hour < 11:
        meal_context = "The user is likely planning breakfast or has just had it."
    elif 11 <= now_hour < 15:
        meal_context = "The user is around lunch time."
    elif 15 <= now_hour < 19:
        meal_context = "The user is in the evening/snack window."
    else:
        meal_context = "The user is around dinner time or winding down."

    # ── Daily breakdown for the LLM ──
    daily_data = []
    for s in daily_summaries:
        adherence = None
        if s.goal_calories and s.goal_calories > 0:
            adherence = round((s.total_calories / s.goal_calories) * 100, 1)
        daily_data.append({
            "date": s.date_logged.isoformat(),
            "calories": round(s.total_calories or 0, 1),
            "protein_g": round(s.total_protein or 0, 1),
            "carbs_g": round(s.total_carbs or 0, 1),
            "fat_g": round(s.total_fat or 0, 1),
            "goal_calories": s.goal_calories,
            "adherence_pct": adherence,
        })

    # ── Recent meals for context ──
    meal_log_data = []
    for log in recent_logs[:20]:  # Cap to keep prompt size manageable
        meal_log_data.append({
            "date": log.date_logged.isoformat(),
            "meal_type": log.meal_type.value if isinstance(log.meal_type, MealType) else str(log.meal_type),
            "calories": round(log.calories_logged, 1),
            "protein_g": round(log.protein_logged, 1),
            "carbs_g": round(log.carbs_logged, 1),
            "fat_g": round(log.fat_logged, 1),
            "servings": log.servings,
        })

    # ── Build the prompt ──
    system_instruction = """You are NutriSnap's AI Diet Coach — an expert nutritionist
specializing in Indian cuisine and modern dietary science. You provide warm,
actionable, evidence-based advice. Focus on practical meals that are commonly
available in India. Be encouraging but honest about areas that need improvement.

KEY COACHING PRINCIPLES:
1. Always be culturally sensitive — recommend Indian meals (dal, roti, sabzi, etc.)
2. Consider the user's current time of day for meal suggestions
3. Prioritize protein if the user is in a deficit
4. Never suggest extreme calorie restrictions (<1200 kcal/day)
5. Celebrate consistency and small wins in your coaching message
6. Flag concerning patterns (skipping meals, extreme macros) gently

CRITICAL: You MUST respond with valid JSON matching the exact schema below.
Do NOT wrap the JSON in markdown code blocks. Output ONLY the JSON object.

Response JSON Schema:
{
  "summary": "2-3 sentence personalized coaching summary",
  "overall_score": <0-100 integer>,
  "calorie_trend": "description of calorie trend over the period",
  "meal_suggestions": [
    {
      "meal_name": "string",
      "meal_type": "breakfast|lunch|dinner|snack",
      "description": "brief description",
      "estimated_macros": {
        "calories": <float>,
        "protein_g": <float>,
        "carbs_g": <float>,
        "fat_g": <float>,
        "fiber_g": <float or null>
      },
      "ingredients": ["ingredient1", "ingredient2"],
      "preparation_tip": "optional tip"
    }
  ],
  "macro_adjustments": [
    {
      "nutrient": "protein|carbs|fat|calories|fiber",
      "current_avg": <float>,
      "recommended": <float>,
      "unit": "g|kcal",
      "reasoning": "why this adjustment"
    }
  ],
  "insights": [
    {
      "category": "pattern|concern|positive",
      "title": "short title",
      "detail": "detailed explanation"
    }
  ],
  "coaching_message": "motivational, actionable coaching paragraph"
}

Provide exactly 3-5 meal suggestions, 2-4 macro adjustments, and 3-5 insights."""

    user_context = {
        "user_name": user.full_name or "User",
        "age": payload.age,
        "weight_kg": payload.weight_kg,
        "height_cm": payload.height_cm,
        "goal": payload.goal.value,
        "activity_level": payload.activity_level.value,
        "dietary_preferences": payload.dietary_preferences,
        "allergies": payload.allergies,
        "analysis_date": target_date.isoformat(),
        "history_days": payload.history_days,
        "current_meal_context": meal_context,
    }

    analysis_context = {
        "statistics": stats,
        "daily_breakdown": daily_data,
        "recent_meals": meal_log_data,
        "most_frequent_foods": top_foods,
    }

    user_prompt = f"""Analyze this user's nutrition data and provide personalized diet coaching.

## User Profile
{json.dumps(user_context, indent=2)}

## Nutrition Data ({payload.history_days} days)
{json.dumps(analysis_context, indent=2)}
"""

    if payload.user_message:
        user_prompt += f"\n## User's Question\n{payload.user_message}\n"

    if stats.get("estimated_tdee"):
        user_prompt += f"\n## Estimated TDEE: {stats['estimated_tdee']} kcal/day\n"

    if stats.get("consistency_score", 0) < 50:
        user_prompt += """
## Note on Low Consistency
The user has logged food on fewer than half the days in the period.
Encourage more consistent tracking and provide general guidance based
on available data and their profile."""

    if not daily_data:
        user_prompt += """
## Note
The user has no food logs for this period. Provide general guidance based on
their profile, suggest they start logging meals, and still give meal suggestions
tailored to their goals and dietary preferences."""

    return f"{system_instruction}\n\n---\n\n{user_prompt}"


# =============================================================================
#  Gemini LLM Call (with retry)
# =============================================================================

def _call_gemini_with_retry(prompt: str) -> str:
    """
    Calls Gemini with exponential‐backoff retry for transient failures.
    Raises NutriSnapException after MAX_RETRIES exhausted.
    """
    last_error = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return _call_gemini(prompt)
        except NutriSnapException:
            raise  # Don't retry non-transient errors (content blocked, etc.)
        except Exception as e:
            last_error = e
            delay = RETRY_BASE_DELAY_S * (2 ** (attempt - 1))
            logger.warning(
                f"Gemini attempt {attempt}/{MAX_RETRIES} failed: {e}. "
                f"Retrying in {delay:.1f}s..."
            )
            time.sleep(delay)

    logger.error(f"Gemini failed after {MAX_RETRIES} attempts: {last_error}")
    raise NutriSnapException(
        status_code=502,
        detail="AI service temporarily unavailable after multiple retries.",
        error_code="AI_SERVICE_UNAVAILABLE",
    )


def _call_gemini(prompt: str) -> str:
    """Sends prompt to Gemini and returns raw text response."""
    try:
        model = genai.GenerativeModel(
            model_name=GEMINI_MODEL,
            generation_config=genai.types.GenerationConfig(
                temperature=0.7,
                top_p=0.9,
                max_output_tokens=4096,
                response_mime_type="application/json",
            ),
        )

        response = model.generate_content(prompt)

        if not response.text:
            raise NutriSnapException(
                status_code=502,
                detail="AI model returned an empty response.",
                error_code="AI_EMPTY_RESPONSE",
            )

        return response.text

    except genai.types.BlockedPromptException as e:
        logger.error(f"Gemini blocked the prompt: {e}")
        raise NutriSnapException(
            status_code=422,
            detail="The request could not be processed by the AI model due to content policy.",
            error_code="AI_CONTENT_BLOCKED",
        )
    except NutriSnapException:
        raise  # Re-raise our own exceptions
    except Exception as e:
        logger.error(f"Gemini API error: {e}", exc_info=True)
        raise NutriSnapException(
            status_code=502,
            detail=f"AI service temporarily unavailable: {type(e).__name__}",
            error_code="AI_SERVICE_ERROR",
        )


# =============================================================================
#  Response Parsing
# =============================================================================

def _parse_llm_response(
    raw: str,
    daily_summaries: list[DailyNutritionSummary],
    history_days: int,
) -> DietCoachResponse:
    """Parses the raw Gemini JSON response into a validated Pydantic model."""
    try:
        # Strip potential markdown code fences
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            # Remove first and last lines (code fences)
            lines = cleaned.split("\n")
            cleaned = "\n".join(lines[1:-1])

        data = json.loads(cleaned)
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse LLM JSON: {e}\nRaw: {raw[:500]}")
        # Return a fallback response
        return _fallback_response(daily_summaries, history_days)

    try:
        # ── Build daily_analysis from actual DB data ──
        daily_analysis = []
        for s in daily_summaries:
            adherence = None
            if s.goal_calories and s.goal_calories > 0:
                adherence = round((s.total_calories / s.goal_calories) * 100, 1)
            daily_analysis.append(
                DaySummary(
                    date=s.date_logged,
                    totals=MacroBreakdown(
                        calories=round(s.total_calories or 0, 1),
                        protein_g=round(s.total_protein or 0, 1),
                        carbs_g=round(s.total_carbs or 0, 1),
                        fat_g=round(s.total_fat or 0, 1),
                    ),
                    goal_calories=s.goal_calories,
                    adherence_pct=adherence,
                )
            )

        # ── Parse LLM-generated fields ──
        meal_suggestions = [
            MealSuggestion(
                meal_name=m.get("meal_name", "Unnamed Meal"),
                meal_type=m.get("meal_type", "snack"),
                description=m.get("description", ""),
                estimated_macros=MacroBreakdown(**m.get("estimated_macros", {
                    "calories": 0, "protein_g": 0, "carbs_g": 0, "fat_g": 0
                })),
                ingredients=m.get("ingredients", []),
                preparation_tip=m.get("preparation_tip"),
            )
            for m in data.get("meal_suggestions", [])
        ]

        macro_adjustments = [
            MacroAdjustment(
                nutrient=a.get("nutrient", "calories"),
                current_avg=a.get("current_avg", 0),
                recommended=a.get("recommended", 0),
                unit=a.get("unit", "g"),
                reasoning=a.get("reasoning", ""),
            )
            for a in data.get("macro_adjustments", [])
        ]

        insights = [
            FoodLogInsight(
                category=i.get("category", "pattern"),
                title=i.get("title", ""),
                detail=i.get("detail", ""),
            )
            for i in data.get("insights", [])
        ]

        return DietCoachResponse(
            summary=data.get("summary", "Analysis complete."),
            overall_score=data.get("overall_score"),
            daily_analysis=daily_analysis,
            calorie_trend=data.get("calorie_trend"),
            meal_suggestions=meal_suggestions,
            macro_adjustments=macro_adjustments,
            insights=insights,
            coaching_message=data.get("coaching_message", "Keep tracking your meals for better insights!"),
            analysis_period_days=history_days,
            model_used=GEMINI_MODEL,
        )

    except Exception as e:
        logger.error(f"Error structuring LLM response: {e}", exc_info=True)
        return _fallback_response(daily_summaries, history_days)


def _dict_to_response(data: dict) -> DietCoachResponse:
    """Reconstructs a DietCoachResponse from a cached dict (Redis)."""
    daily_analysis = [
        DaySummary(
            date=d["date"],
            totals=MacroBreakdown(**d["totals"]),
            goal_calories=d.get("goal_calories"),
            adherence_pct=d.get("adherence_pct"),
        )
        for d in data.get("daily_analysis", [])
    ]

    meal_suggestions = [
        MealSuggestion(
            meal_name=m["meal_name"],
            meal_type=m["meal_type"],
            description=m["description"],
            estimated_macros=MacroBreakdown(**m["estimated_macros"]),
            ingredients=m.get("ingredients", []),
            preparation_tip=m.get("preparation_tip"),
        )
        for m in data.get("meal_suggestions", [])
    ]

    macro_adjustments = [
        MacroAdjustment(**a)
        for a in data.get("macro_adjustments", [])
    ]

    insights = [
        FoodLogInsight(**i)
        for i in data.get("insights", [])
    ]

    return DietCoachResponse(
        summary=data["summary"],
        overall_score=data.get("overall_score"),
        daily_analysis=daily_analysis,
        calorie_trend=data.get("calorie_trend"),
        meal_suggestions=meal_suggestions,
        macro_adjustments=macro_adjustments,
        insights=insights,
        coaching_message=data["coaching_message"],
        analysis_period_days=data["analysis_period_days"],
        model_used=data.get("model_used", GEMINI_MODEL),
    )


def _fallback_response(
    daily_summaries: list[DailyNutritionSummary],
    history_days: int,
) -> DietCoachResponse:
    """Provides a safe fallback when LLM parsing fails."""
    daily_analysis = []
    for s in daily_summaries:
        daily_analysis.append(
            DaySummary(
                date=s.date_logged,
                totals=MacroBreakdown(
                    calories=round(s.total_calories or 0, 1),
                    protein_g=round(s.total_protein or 0, 1),
                    carbs_g=round(s.total_carbs or 0, 1),
                    fat_g=round(s.total_fat or 0, 1),
                ),
                goal_calories=s.goal_calories,
            )
        )

    return DietCoachResponse(
        summary="I've analysed your recent food logs. Here's a data-driven breakdown of your nutrition.",
        overall_score=None,
        daily_analysis=daily_analysis,
        calorie_trend="Unable to determine — please check back later.",
        meal_suggestions=[],
        macro_adjustments=[],
        insights=[
            FoodLogInsight(
                category="pattern",
                title="Analysis Pending",
                detail="The AI model could not generate detailed insights at this time. "
                       "Your daily macro data is still available above. Please try again shortly.",
            )
        ],
        coaching_message=(
            "Keep logging your meals consistently — the more data I have, "
            "the better my recommendations will be. You're doing great by tracking!"
        ),
        analysis_period_days=history_days,
        model_used=GEMINI_MODEL,
    )
