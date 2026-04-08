"""
NutriSnap Activity Logging Models
==================================
Stores individual food logs, daily progress summaries, and weight history.
"""

import enum
from datetime import datetime, timezone

from sqlalchemy import Column, Integer, Float, ForeignKey, DateTime, Date, Enum, Index
from sqlalchemy.orm import relationship

from app.models.base import Base


class MealType(str, enum.Enum):
    """Standard meal classifications."""
    BREAKFAST = "breakfast"
    LUNCH = "lunch"
    DINNER = "dinner"
    SNACK = "snack"


class FoodLog(Base):
    """
    An instance of a user eating a specific food at a specific time.
    Note: Macros are snapshotted to prevent historical data changes if the master Food item is altered.
    """
    __tablename__ = "food_logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    food_id = Column(Integer, ForeignKey("foods.id", ondelete="SET NULL"), nullable=True)
    
    meal_type = Column(
        Enum(MealType, name="mealtype", create_constraint=True, native_enum=False), 
        nullable=False
    )
    
    # When the user actually ate it, vs which day it belongs to for tracking
    consumed_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    date_logged = Column(Date, nullable=False) 
    
    # Portion sizing
    servings = Column(Float, nullable=False, default=1.0)
    
    # Snapshotted Macro Totals for *this specific log*
    calories_logged = Column(Float, nullable=False)
    protein_logged = Column(Float, nullable=False)
    carbs_logged = Column(Float, nullable=False)
    fat_logged = Column(Float, nullable=False)
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="logs")

    __table_args__ = (
        # Critical index for retrieving a specific day's logs instantly
        Index("ix_food_logs_user_date", "user_id", "date_logged"),
    )


class DailyNutritionSummary(Base):
    """
    Pre-aggregated daily totals for a user.
    Prevents running expensive SUM() queries iteratively on the dashboard.
    """
    __tablename__ = "daily_nutrition_summary"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    date_logged = Column(Date, nullable=False)
    
    total_calories = Column(Float, default=0.0)
    total_protein = Column(Float, default=0.0)
    total_carbs = Column(Float, default=0.0)
    total_fat = Column(Float, default=0.0)
    
    goal_calories = Column(Float, nullable=True) 
    
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    user = relationship("User", back_populates="summaries")

    __table_args__ = (
        # Ensures exactly one summary row per user per day
        Index("ix_daily_summary_user_date", "user_id", "date_logged", unique=True),
    )


class UserWeightHistory(Base):
    """
    Time-series data for a user's weight fluctuations.
    """
    __tablename__ = "user_weight_history"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    weight_kg = Column(Float, nullable=False)
    
    date_logged = Column(Date, nullable=False)
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="weight_history")

    __table_args__ = (
        Index("ix_weight_history_user_date", "user_id", "date_logged"),
    )
