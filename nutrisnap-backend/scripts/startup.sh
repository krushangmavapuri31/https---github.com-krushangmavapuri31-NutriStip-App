#!/bin/bash
# =============================================================================
#  NutriSnap Backend — Container Startup Script
#  Optional: use this instead of the CMD in Dockerfile for migrations
# =============================================================================

set -euo pipefail

echo "🚀 NutriSnap Backend - Starting..."
echo "   Environment: ${APP_ENV:-development}"
echo "   Database:    ${DATABASE_URL:-not set}"

# ── Wait for database to be truly ready ──
echo "⏳ Waiting for PostgreSQL..."
for i in $(seq 1 30); do
    if python -c "
from sqlalchemy import create_engine, text
engine = create_engine('${DATABASE_URL}')
with engine.connect() as conn:
    conn.execute(text('SELECT 1'))
print('connected')
" 2>/dev/null; then
        echo "✅ PostgreSQL is ready"
        break
    fi
    echo "   Attempt $i/30..."
    sleep 2
done

# ── Run Alembic migrations (if configured) ──
if [ -f "alembic.ini" ]; then
    echo "🔄 Running database migrations..."
    alembic upgrade head
    echo "✅ Migrations complete"
else
    echo "⚠️  No alembic.ini found — skipping migrations"
    echo "   Creating tables from ORM models..."
    python -c "
from app.models.base import Base
from app.models import *
from app.db.database import engine
Base.metadata.create_all(bind=engine)
print('Tables created successfully')
"
    echo "✅ Tables created"
fi

# ── Start uvicorn ──
echo "🌐 Starting uvicorn..."
exec uvicorn app.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --workers "${WEB_CONCURRENCY:-4}" \
    --proxy-headers \
    --forwarded-allow-ips "*" \
    --access-log
