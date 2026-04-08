# =============================================================================
#  NutriSnap Backend — Production Dockerfile
#  Multi-stage build for minimal image size (~150MB vs ~1.2GB)
# =============================================================================

# ── Stage 1: Builder ─────────────────────────────────────────────────────────
FROM python:3.12-slim AS builder

WORKDIR /build

# Install build-time system dependencies (gcc needed for psycopg2, bcrypt)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python deps into a virtual env
COPY requirements.txt .
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt


# ── Stage 2: Runtime ─────────────────────────────────────────────────────────
FROM python:3.12-slim AS runtime

# Metadata
LABEL maintainer="NutriSnap Team"
LABEL description="NutriSnap FastAPI Backend — AI-powered nutrition tracking"
LABEL version="1.0.0"

# Runtime system deps (libpq for PostgreSQL client)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        libpq5 \
        curl \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user for security
RUN groupadd --gid 1000 nutrisnap && \
    useradd --uid 1000 --gid nutrisnap --shell /bin/bash --create-home nutrisnap

# Copy the pre-built venv from builder stage
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Set working directory
WORKDIR /app

# Copy application source code
COPY --chown=nutrisnap:nutrisnap . .

# Remove files not needed in the container
RUN rm -rf venv/ __pycache__/ .env .env.example \
    pyright_errors* pyrightconfig.json \
    *.pyc .git/ .gitignore

# Switch to non-root user
USER nutrisnap

# Expose FastAPI port
EXPOSE 8000

# Health check — verifies the app responds to /health
HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run with uvicorn (production workers)
# Workers are configurable via WEB_CONCURRENCY env var
CMD ["uvicorn", "app.main:app", \
     "--host", "0.0.0.0", \
     "--port", "8000", \
     "--workers", "4", \
     "--proxy-headers", \
     "--forwarded-allow-ips", "*", \
     "--access-log"]
