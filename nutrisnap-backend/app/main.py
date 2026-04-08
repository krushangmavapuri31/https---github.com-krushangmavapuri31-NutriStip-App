"""
NutriSnap FastAPI Application Entry Point
===========================================
Initializes the FastAPI app with:
  - CORS middleware
  - Global exception handlers
  - API v1 router mounting
  - Health check endpoint
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.api.v1.auth.router import router as auth_router
from app.api.v1.foods.router import router as foods_router
from app.api.v1.food_logs.router import router as food_logs_router
from app.api.v1.ai.router import router as ai_router
from app.api.v1.subscriptions.router import router as subscriptions_router


# =============================================================================
#  Application Lifespan (startup / shutdown events)
# =============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle — runs on startup and shutdown."""
    # ── Startup ──
    import logging
    logging.basicConfig(
        level=logging.DEBUG if settings.DEBUG else logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    )
    logger = logging.getLogger(__name__)
    logger.info(
        f"🚀 {settings.APP_NAME} starting in {settings.APP_ENV} mode"
    )

    # Auto-create tables in development (for SQLite / first-run)
    if settings.APP_ENV == "development":
        from app.models.base import Base
        from app.db.database import engine
        # Import all models so Base.metadata knows about them
        import app.models.user
        import app.models.food
        import app.models.log
        import app.models.subscription
        Base.metadata.create_all(bind=engine)
        logger.info("📦 Database tables created/verified")

    yield
    # ── Shutdown ──
    logging.getLogger(__name__).info(f"🛑 {settings.APP_NAME} shutting down")


# =============================================================================
#  FastAPI Application
# =============================================================================

app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "AI-powered nutrition tracking and diet coaching platform. "
        "Built for the Indian market with localized food databases."
    ),
    version="1.0.0",
    docs_url="/docs" if not settings.is_production else None,
    redoc_url="/redoc" if not settings.is_production else None,
    lifespan=lifespan,
)


# =============================================================================
#  Middleware
# =============================================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =============================================================================
#  Exception Handlers
# =============================================================================

register_exception_handlers(app)


# =============================================================================
#  Route Registration
# =============================================================================

# API v1 — Authentication
app.include_router(auth_router, prefix=settings.API_V1_PREFIX)
app.include_router(foods_router, prefix=settings.API_V1_PREFIX)
app.include_router(food_logs_router, prefix=settings.API_V1_PREFIX)
app.include_router(ai_router, prefix=settings.API_V1_PREFIX)
app.include_router(subscriptions_router, prefix=settings.API_V1_PREFIX)


# =============================================================================
#  Health Check
# =============================================================================

@app.get(
    "/health",
    tags=["System"],
    summary="Health check",
    response_model=dict,
)
async def health_check():
    """Simple readiness probe for load balancers and orchestrators."""
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": "1.0.0",
    }
