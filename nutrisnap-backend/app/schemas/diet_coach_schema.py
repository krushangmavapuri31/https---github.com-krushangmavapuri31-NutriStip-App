"""
NutriSnap AI Diet Coach Schemas
================================
Pydantic models for the AI-powered diet coaching endpoint.
Handles user context ingestion and structured coaching responses.

Features:
  - Comprehensive validation with sensible defaults
  - Rich field descriptions for auto-generated API docs
  - JSON-serializable with `model_config` for ORM compatibility
"""

import enum
from datetime import date
from typing import Optional, List
from pydantic import BaseModel, Field, model_validator


# =============================================================================
#  Enums
# =============================================================================

class DietGoal(str, enum.Enum):
    """User's primary dietary objective."""
    LOSE_WEIGHT = "lose_weight"
    GAIN_MUSCLE = "gain_muscle"
    MAINTAIN = "maintain"
    GENERAL_HEALTH = "general_health"
    IMPROVE_ENERGY = "improve_energy"
    MANAGE_DIABETES = "manage_diabetes"


class ActivityLevel(str, enum.Enum):
    """Self-reported physical activity level."""
    SEDENTARY = "sedentary"
    LIGHTLY_ACTIVE = "lightly_active"
    MODERATELY_ACTIVE = "moderately_active"
    VERY_ACTIVE = "very_active"
    ATHLETE = "athlete"


# =============================================================================
#  Request
# =============================================================================

class DietCoachRequest(BaseModel):
    """
    Input payload for the /ai/diet-coach endpoint.
    Provides user context so the LLM can reason about personalized advice.
    """
    # ── User profile context ──
    age: Optional[int] = Field(
        None, ge=10, le=120,
        description="User's age in years.",
        examples=[25],
    )
    weight_kg: Optional[float] = Field(
        None, gt=20, le=300,
        description="Current body weight in kg.",
        examples=[70.5],
    )
    height_cm: Optional[float] = Field(
        None, gt=100, le=250,
        description="Height in cm.",
        examples=[175.0],
    )
    goal: DietGoal = Field(
        DietGoal.GENERAL_HEALTH,
        description="Primary dietary goal.",
        examples=["lose_weight"],
    )
    activity_level: ActivityLevel = Field(
        ActivityLevel.MODERATELY_ACTIVE,
        description="Self-reported activity level.",
        examples=["moderately_active"],
    )

    # ── Preferences & restrictions ──
    dietary_preferences: List[str] = Field(
        default_factory=list,
        description="E.g. ['vegetarian', 'no dairy', 'low carb'].",
        examples=[["vegetarian", "high protein"]],
    )
    allergies: List[str] = Field(
        default_factory=list,
        description="E.g. ['peanuts', 'gluten'].",
        examples=[["peanuts"]],
    )

    # ── Date range for analysis ──
    analysis_date: Optional[date] = Field(
        None,
        description="Specific date to analyze (defaults to today).",
    )
    history_days: int = Field(
        7, ge=1, le=30,
        description="Number of past days to include in trend analysis.",
        examples=[7],
    )

    # ── Free-form user question ──
    user_message: Optional[str] = Field(
        None, max_length=500,
        description="Optional natural-language question or concern.",
        examples=["I feel tired after lunch. What should I eat?"],
    )

    @model_validator(mode="after")
    def validate_body_metrics(self):
        """Warn-style: if one body metric is given, suggest others for TDEE."""
        provided = sum([
            self.weight_kg is not None,
            self.height_cm is not None,
            self.age is not None,
        ])
        # Allow partial — the service handles None gracefully
        return self


# =============================================================================
#  Response Sub-Models
# =============================================================================

class MacroBreakdown(BaseModel):
    """Nutritional macro breakdown for a single day or recommendation."""
    calories: float = Field(..., description="Total calories (kcal).")
    protein_g: float = Field(..., description="Protein in grams.")
    carbs_g: float = Field(..., description="Carbohydrates in grams.")
    fat_g: float = Field(..., description="Fat in grams.")
    fiber_g: Optional[float] = Field(None, description="Fiber in grams (if available).")


class DaySummary(BaseModel):
    """Summary of a single day's nutrition as analysed by the coach."""
    date: date
    totals: MacroBreakdown
    goal_calories: Optional[float] = None
    adherence_pct: Optional[float] = Field(
        None, ge=0, le=300,
        description="Percentage of daily calorie goal achieved.",
    )


class MealSuggestion(BaseModel):
    """A single meal recommendation from the coach."""
    meal_name: str = Field(..., description="E.g. 'Paneer Tikka Wrap'")
    meal_type: str = Field(..., description="breakfast / lunch / dinner / snack")
    description: str = Field(..., description="Brief description of the meal.")
    estimated_macros: MacroBreakdown
    ingredients: List[str] = Field(default_factory=list)
    preparation_tip: Optional[str] = None


class MacroAdjustment(BaseModel):
    """A specific macro adjustment recommendation."""
    nutrient: str = Field(..., description="E.g. 'protein', 'carbs', 'fat', 'calories'")
    current_avg: float = Field(..., description="Current daily average intake.")
    recommended: float = Field(..., description="Recommended daily target.")
    unit: str = Field("g", description="Unit of measurement.")
    reasoning: str = Field(..., description="Why this adjustment is suggested.")


class FoodLogInsight(BaseModel):
    """Analysis insight extracted from the user's food logs."""
    category: str = Field(
        ...,
        description="E.g. 'pattern', 'concern', 'positive'",
    )
    title: str
    detail: str


# =============================================================================
#  Top-Level Response
# =============================================================================

class DietCoachResponse(BaseModel):
    """
    Complete AI Diet Coach response combining analysis, suggestions,
    and actionable recommendations.

    The response is structured into five sections:
    1. **Summary & Score** — High-level overview
    2. **Daily Analysis** — Day-by-day macro breakdown from real data
    3. **Meal Suggestions** — LLM-generated, culturally relevant meals
    4. **Macro Adjustments** — Data-driven nutrient recommendations
    5. **Insights & Coaching** — Behavioural patterns and motivation
    """
    # ── High-level summary ──
    summary: str = Field(
        ...,
        description="2-3 sentence personalized coaching summary.",
    )
    overall_score: Optional[int] = Field(
        None, ge=0, le=100,
        description="Overall diet score out of 100.",
    )

    # ── Calorie & Macro Analysis ──
    daily_analysis: List[DaySummary] = Field(
        default_factory=list,
        description="Day-by-day nutrition breakdown.",
    )
    calorie_trend: Optional[str] = Field(
        None,
        description="Trend description (e.g. 'decreasing over the week').",
    )

    # ── Meal Suggestions ──
    meal_suggestions: List[MealSuggestion] = Field(
        default_factory=list,
        description="Personalized meal recommendations.",
    )

    # ── Macro Adjustments ──
    macro_adjustments: List[MacroAdjustment] = Field(
        default_factory=list,
        description="Specific nutrient adjustment recommendations.",
    )

    # ── Food Log Insights ──
    insights: List[FoodLogInsight] = Field(
        default_factory=list,
        description="Pattern-based insights from the user's food logs.",
    )

    # ── Coaching message ──
    coaching_message: str = Field(
        ...,
        description="Motivational, actionable coaching paragraph.",
    )

    # ── Metadata ──
    analysis_period_days: int = Field(..., description="Number of days analysed.")
    model_used: str = Field("gemini-2.0-flash", description="LLM model identifier.")
