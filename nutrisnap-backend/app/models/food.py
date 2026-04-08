"""
NutriSnap Food Models
======================
Centralized food catalog and barcode mapping tables.
"""

from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship

from app.models.base import Base


class Food(Base):
    """
    The master food catalog item. 
    Indexed externally by Elasticsearch for fast text search.
    """
    __tablename__ = "foods"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    brand = Column(String(255), nullable=True)
    
    # Nutritional Info (per serving size)
    serving_size_g = Column(Float, nullable=False)
    calories = Column(Float, nullable=False)
    protein_g = Column(Float, nullable=False)
    carbs_g = Column(Float, nullable=False)
    fat_g = Column(Float, nullable=False)
    
    # Optional Micros
    fiber_g = Column(Float, default=0.0)
    sodium_mg = Column(Float, default=0.0)
    
    # Admins/AI verified the nutritional integrity
    is_verified = Column(Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    
    # Relationships
    barcodes = relationship("FoodBarcode", back_populates="food", cascade="all, delete-orphan")


class FoodBarcode(Base):
    """
    Maps 1D/2D barcodes (EAN-13, UPC) to a specific Food item.
    One food can have multiple barcodes (e.g., varying package sizes of same food).
    """
    __tablename__ = "food_barcodes"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    food_id = Column(Integer, ForeignKey("foods.id", ondelete="CASCADE"), nullable=False)
    barcode = Column(String(50), unique=True, index=True, nullable=False)
    
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    
    # Relationships
    food = relationship("Food", back_populates="barcodes")
