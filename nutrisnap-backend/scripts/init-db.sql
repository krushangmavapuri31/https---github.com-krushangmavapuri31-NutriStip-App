-- =============================================================================
--  NutriSnap Database Initialization
--  Runs automatically on first `docker compose up` via the postgres entrypoint
-- =============================================================================

-- Enable useful extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";   -- Fuzzy text search for foods

-- Grant privileges (safety net — the user already owns the DB)
ALTER DATABASE nutrisnap_db SET timezone TO 'UTC';

-- Log successful initialization
DO $$
BEGIN
  RAISE NOTICE '✅ NutriSnap database initialized successfully';
END
$$;
