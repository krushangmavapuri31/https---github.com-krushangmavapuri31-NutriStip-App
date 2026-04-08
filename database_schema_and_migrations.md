# NutriSnap Database Schema & SQL Migrations

This blueprint outlines the complete PostgreSQL database schema for NutriSnap, using SQLAlchemy ORM models, an Alembic migration setup, and aggressive index optimizations to handle large-scale food searches and logging.

## 1. SQLAlchemy ORM Models (Schema Definition)

These models represent the exact state of the database and serve as the single source of truth for Alembic to auto-generate SQL migrations.

**File:** `app/models/schema.py`

```python
from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Date, Enum, Index
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime
import enum

Base = declarative_base()

# --- Enums ---
class UserRole(enum.Enum):
    USER = "user"
    ADMIN = "admin"

class SubscriptionTier(enum.Enum):
    FREE = "free"
    PREMIUM = "premium"
    PRO = "pro"

class MealType(enum.Enum):
    BREAKFAST = "breakfast"
    LUNCH = "lunch"
    DINNER = "dinner"
    SNACK = "snack"

# --- Tables ---

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    role = Column(Enum(UserRole), default=UserRole.USER)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    logs = relationship("FoodLog", back_populates="user", cascade="all, delete-orphan")
    summaries = relationship("DailyNutritionSummary", back_populates="user", cascade="all, delete-orphan")
    weight_history = relationship("UserWeightHistory", back_populates="user", cascade="all, delete-orphan")
    subscription = relationship("Subscription", back_populates="user", uselist=False, cascade="all, delete-orphan")

class Subscription(Base):
    __tablename__ = "subscriptions"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    tier = Column(Enum(SubscriptionTier), default=SubscriptionTier.FREE)
    razorpay_subscription_id = Column(String(255), unique=True, nullable=True)
    valid_until = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="subscription")

class Food(Base):
    __tablename__ = "foods"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    brand = Column(String(255), nullable=True)
    serving_size_g = Column(Float, nullable=False)
    calories = Column(Float, nullable=False)
    protein_g = Column(Float, nullable=False)
    carbs_g = Column(Float, nullable=False)
    fat_g = Column(Float, nullable=False)
    fiber_g = Column(Float, default=0.0)
    sodium_mg = Column(Float, default=0.0)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    barcodes = relationship("FoodBarcode", back_populates="food", cascade="all, delete-orphan")

class FoodBarcode(Base):
    __tablename__ = "food_barcodes"
    id = Column(Integer, primary_key=True, index=True)
    food_id = Column(Integer, ForeignKey("foods.id", ondelete="CASCADE"), nullable=False)
    barcode = Column(String(50), unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    food = relationship("Food", back_populates="barcodes")

class FoodLog(Base):
    __tablename__ = "food_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    food_id = Column(Integer, ForeignKey("foods.id", ondelete="SET NULL"), nullable=True)
    meal_type = Column(Enum(MealType), nullable=False)
    consumed_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    date_logged = Column(Date, nullable=False) 
    servings = Column(Float, nullable=False, default=1.0)
    
    # Snapshotting exactly what was consumed, independent of the food catalog changing later
    calories_logged = Column(Float, nullable=False)
    protein_logged = Column(Float, nullable=False)
    carbs_logged = Column(Float, nullable=False)
    fat_logged = Column(Float, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="logs")

    __table_args__ = (
        # Critical index for fetching a user's logs for a specific day instantly
        Index("ix_food_logs_user_date", "user_id", "date_logged"),
    )

class DailyNutritionSummary(Base):
    __tablename__ = "daily_nutrition_summary"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    date_logged = Column(Date, nullable=False)
    
    total_calories = Column(Float, default=0.0)
    total_protein = Column(Float, default=0.0)
    total_carbs = Column(Float, default=0.0)
    total_fat = Column(Float, default=0.0)
    goal_calories = Column(Float, nullable=True) 
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        # Unique composite index ensuring exactly one summary row per user per day
        Index("ix_daily_summary_user_date", "user_id", "date_logged", unique=True),
    )
    user = relationship("User", back_populates="summaries")

class UserWeightHistory(Base):
    __tablename__ = "user_weight_history"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    weight_kg = Column(Float, nullable=False)
    date_logged = Column(Date, nullable=False, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="weight_history")

    __table_args__ = (
        Index("ix_weight_history_user_date", "user_id", "date_logged"),
    )
```

---

## 2. Alembic Migration Example (Auto-Generated)

When you run `alembic revision --autogenerate -m "Initial schema"`, Alembic will read the models above and produce a script like this to apply the SQL changes to PostgreSQL safely.

**File:** `alembic/versions/xxxx_initial_schema.py`

```python
"""Initial schema

Revision ID: xxxx
Revises: 
Create Date: 2026-03-29 01:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'xxxx'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    # 1. Create Enums
    sa.Enum('USER', 'ADMIN', name='userrole').create(op.get_bind())
    sa.Enum('FREE', 'PREMIUM', 'PRO', name='subscriptiontier').create(op.get_bind())
    sa.Enum('BREAKFAST', 'LUNCH', 'DINNER', 'SNACK', name='mealtype').create(op.get_bind())
    
    # 2. Create Users Table
    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        # ... other columns omitted for brevity ...
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)
    
    # 3. Create Daily Nutrition Summary Table
    op.create_table('daily_nutrition_summary',
        # Columns...
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('date_logged', sa.Date(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_daily_summary_user_date', 'daily_nutrition_summary', ['user_id', 'date_logged'], unique=True)
    
    # 4. Trigram Extension (Manual Edit in auto-generated script)
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm;")
    op.execute("CREATE INDEX ix_foods_name_trgm ON foods USING gin (name gin_trgm_ops);")

def downgrade() -> None:
    # Drops tables and enums in reverse order
    op.drop_index('ix_foods_name_trgm', table_name='foods', postgresql_using='gin')
    op.drop_table('daily_nutrition_summary')
    op.drop_table('users')
    # ... drops omitted for brevity ...
```

---

## 3. Index Optimization Strategies

### A. Fast Food Search (pg_trgm extension)
Typing "Chapati" vs "Chapatti" requires fuzzy matching. B-Tree indexes fall apart on `LIKE '%chapa%'`.
- **Strategy:** We create a GIN index on the `foods.name` column utilizing PostgreSQL's `pg_trgm` extension.
- **SQL Execution:** `CREATE INDEX ix_foods_name_trgm ON foods USING gin (name gin_trgm_ops);`
- **Why:** This makes similarity searches (`name ILIKE '%query%'` or purely fuzzy matching) lightning fast.

### B. User Nutrition Analytics (Pre-Aggregation & Composite B-Trees)
- **Problem:** Constantly running `SUM(calories)` across millions of `food_logs` rows every time the user opens the app will crash the database.
- **Strategy (Denormalization):** Use the `daily_nutrition_summary` table. We update it asynchronously (via Celery) or inside the save transaction whenever a user logs a food.
- **Strategy (Indexing):** The composite index `ix_daily_summary_user_date (user_id, date_logged)` ensures looking up a user's dashboard data is an instant O(log N) operation. 

### C. Large-Scale Logging (BRIN Indexes - Future Proofing)
- **Problem:** When `food_logs` reaches tens of millions of rows, B-Tree indexes on timestamps become huge and bloat RAM.
- **Strategy:** If we often query logs sequentially by `consumed_at` to bulk export data, we should apply a **BRIN (Block Range Index)** to `consumed_at`. BRIN indexes take up megabytes where B-Trees take gigabytes.
- **Future Implementation (Alembic):** `op.create_index('ix_food_logs_time_brin', 'food_logs', ['consumed_at'], postgresql_using='brin')`

---

## 4. Database Initialization Script (`initial_data.py`)

A script to push seed data right after migrations have run.

**File:** `app/db/initial_data.py`

```python
import logging
from app.db.database import SessionLocal
from app.models.schema import User, UserRole, Food

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_db(db) -> None:
    # Ensure superuser exists
    user = db.query(User).filter(User.email == "admin@nutrisnap.com").first()
    if not user:
        admin_user = User(
            email="admin@nutrisnap.com",
            hashed_password="hashed_secure_password", # Emulate secure hashing
            full_name="NutriSnap Admin",
            role=UserRole.ADMIN
        )
        db.add(admin_user)
        db.commit()
        logger.info("Admin user created.")

    # Core Indian Foods Seed
    food = db.query(Food).filter(Food.name == "1 Roti (Wheat)").first()
    if not food:
        roti = Food(
            name="1 Roti (Wheat)",
            serving_size_g=30.0,
            calories=85.0,
            protein_g=3.0,
            carbs_g=17.0,
            fat_g=0.5,
            is_verified=True
        )
        db.add(roti)
        db.commit()
        logger.info("Seed foods generated.")

def main() -> None:
    logger.info("Creating initial data...")
    db = SessionLocal()
    init_db(db)
    logger.info("Initial data created.")

if __name__ == "__main__":
    main()
```
