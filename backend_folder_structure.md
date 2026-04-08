# NutriSnap FastAPI Backend Folder Structure

This document outlines a highly scalable, production-grade folder structure for the NutriSnap FastAPI backend. 

We follow a **Modular Monolith** pattern. Logic is strictly divided into distinct architectural layers (`routers`, `services`, `models`, `schemas`). This separation of concerns ensures that scaling—and eventually splitting specific domains (like AI or Logging) into independent Microservices—is as simple as decoupling a few Python modules.

## 1. Complete Directory Tree

```text
nutrisnap-backend/
├── alembic/                  # Alembic database migration scripts
│   ├── versions/             # Auto-generated schema migration files
│   └── env.py                # Alembic environment and metadata configurations
├── app/                      # Main application source code
│   ├── api/                  # API routing layer (Controllers)
│   │   ├── dependencies/     # Common FastAPI dependencies (get_db, current_user)
│   │   └── v1/               # API Version 1
│   │       ├── auth/         # Authentication & token generation routes
│   │       ├── users/        # User profile & subscription management routes
│   │       ├── food/         # Food catalog & search routes
│   │       ├── logs/         # Meal logging & weight tracking routes
│   │       ├── analytics/    # Progress analytics routes
│   │       └── ai/           # AI food recognition & AI diet coach routes
│   ├── core/                 # Core application configuration
│   │   ├── config.py         # Pydantic BaseSettings (env vars, DB URIs)
│   │   ├── security.py       # Password hashing, JWT encoding/decoding
│   │   ├── exceptions.py     # Custom global exception handlers
│   │   └── celery_app.py     # Celery instance & broker configuration
│   ├── db/                   # Database connection and session management
│   │   ├── database.py       # SQLAlchemy engine and sessionmaker
│   │   ├── elasticsearch.py  # Elasticsearch client connection
│   │   └── redis.py          # Redis client connection and cache helpers
│   ├── models/               # SQLAlchemy ORM models (Database Tables)
│   │   ├── base.py           # Base model class
│   │   ├── user.py           # User & Subscription models
│   │   ├── food.py           # Custom food & catalog models
│   │   └── log.py            # Meal log & weight history models
│   ├── schemas/              # Pydantic schemas (Data Validation & Serialization)
│   │   ├── user_schema.py    # UserCreate, UserResponse, Token schemas
│   │   ├── food_schema.py    # FoodItem, SearchResult schemas
│   │   ├── log_schema.py     # MealLogCreate, DailySummary schemas
│   │   └── ai_schema.py      # AIInferenceRequest, CoachMessage schemas
│   ├── services/             # Business logic layer
│   │   ├── auth_service.py         # Login logic, JWT issuance
│   │   ├── user_service.py         # Profile management, preference updates
│   │   ├── food_service.py         # DB CRUD + Elasticsearch syncing
│   │   ├── logging_service.py      # Calorie math, macro aggregations
│   │   ├── analytics_service.py    # Weekly/Monthly progress calculations
│   │   ├── subscription_service.py # Stripe/Razorpay webhook handling
│   │   └── ai_service.py           # External API calls (Gemini/OpenAI) + CV logic
│   ├── utils/                # Helper functions and utilities
│   │   ├── email.py          # SMTP / SendGrid integrations
│   │   ├── s3.py             # AWS S3 / GCS file upload handlers
│   │   └── formatting.py     # Date formatting, common parsers
│   ├── worker/               # Background task definitions (Celery workers)
│   │   ├── tasks_email.py    # Async email tasks
│   │   ├── tasks_analytics.py# Scheduled analytics generation
│   │   └── tasks_sync.py     # Wearable/Third-party data sync
│   └── main.py               # FastAPI application instance & entry point
├── tests/                    # Testing Configuration (Pytest)
│   ├── conftest.py           # Pytest fixtures (Test DB setup, Mocked APIs)
│   ├── api/                  # Integration tests for FastAPI endpoints
│   ├── crud/                 # Database operation tests
│   └── services/             # Unit tests for core business logic
├── .dockerignore             # Exclude files from Docker context
├── .env.example              # Example environment variables template
├── .gitignore                # Git ignore rules
├── alembic.ini               # Alembic configuration file
├── docker-compose.yml        # Multi-container orchestration (App, Postgres, Redis)
├── Dockerfile                # Docker image build instructions for the FastAPI app
└── requirements.txt          # Python project dependencies (or pyproject.toml)
```

## 2. Explanation of Architectural Layers

### Routers (`app/api/`)
This is the **presentation layer**. The files here (e.g., `app/api/v1/auth/`) handle incoming HTTP requests. They utilize FastAPI's built-in dependency injection for authentication (`dependencies/`), validate incoming JSON bodies using Pydantic schemas, and define standard HTTP responses. *They contain absolutely no business logic.* Instead, they simply call functions from the `services` layer.

### Models (`app/models/`)
This is the **data access layer**. Here, SQLAlchemy ORM classes are defined. These Python classes map directly to PostgreSQL database tables. For example, `app/models/user.py` contains the `User` class mapping to `id`, `email`, `hashed_password`, etc.

### Schemas (`app/schemas/`)
This layer handles **data validation and serialization** using Pydantic. It strictly dictates the shape of the data entering the application (e.g., `UserCreate` enforcing minimum password lengths) and the data leaving the application (e.g., `UserResponse` stripping out the `hashed_password` before sending JSON back to the Flutter app).

### Services (`app/services/`)
This is the **business logic layer**, where the core intelligence of NutriSnap resides.
For example, when a user logs a meal:
1. The Router receives the request.
2. The Router passes the data to `logging_service.py`.
3. The Service retrieves the food's calories from the DB, calculates specific macronutrients based on the portion size, creates the Database Model, and updates the Redis Daily Log Cache.
By keeping this logic completely decoupled from the Routers, we can reuse these Service functions anywhere (e.g., calling `logging_service.py` directly from a background Celery worker syncing Apple Watch data).

### Core (`app/core/`)
Handles the central skeleton of the application. High-level behaviors like global CORS config, loading environment variables safely via `pydantic-settings` (`config.py`), central JWT token signing logic (`security.py`), and configuring the Celery application (`celery_app.py`) live here.

### Database (`app/db/`)
Manages the actual persistent connections. It establishes the SQLAlchemy session pool, ensuring thread safety and async DB accesses. It also contains connection initialization scripts for `redis.py` and `elasticsearch.py`.

### Utils (`app/utils/`)
Reusable "dumb" functions that don't depend on application state. Sending templated emails, uploading a profile picture to S3, or standardizing timezone dates all happen here.

## 3. Configuration & Tooling

- **Alembic Migration Setup (`alembic/` & `alembic.ini`):** Tracks changes in the `app/models/` and generates SQL commands to update the PostgreSQL schema automatically without losing data.
- **Docker Configuration (`Dockerfile` & `docker-compose.yml`):** The `Dockerfile` packages the FastAPI app, installing Python dependencies and exposing port `8000`. The `docker-compose.yml` orchestrates the local development environment, spinning up the FastAPI App, PostgreSQL, Redis, and Elasticsearch simultaneously.
- **Environment Configuration (`.env.example` & `app/core/config.py`):** Development secrets, DB URIs, and API keys are stored in an uncommitted `.env` file and parsed safely using Pydantic`s BaseSettings.
- **Testing Structure (`tests/`):** A Pytest-driven folder to ensure high reliability. `conftest.py` spins up a temporary SQLite database (or Postgres test DB) for mocking DB states. Integration tests ping the live Router endpoints, while Unit tests directly execute methods inside the Services.

## 4. Scaling Towards Microservices

If the **AI Service** experiences massive load and needs autonomous scaling (e.g., deploying on GPU-heavy instances):
1. Create a new repository.
2. Copy `app/api/v1/ai/`, `app/services/ai_service.py`, and `app/schemas/ai_schema.py`.
3. Containerize it, leaving the Core application untouched.
The decoupled Domain-Driven folders make this extraction painless.
