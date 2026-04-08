"""
NutriSnap Redis Client
========================
Redis connection for JWT blacklisting, session caching, and rate limiting.

In development mode, Redis operations are non-critical and fail gracefully
so the app works even without a Redis server.
"""

import logging
from typing import Optional
import redis

from app.core.config import settings

logger = logging.getLogger(__name__)

# Lazy-initialized Redis connection pool
_redis_client: Optional[redis.Redis] = None
_redis_available: Optional[bool] = None


def get_redis_client() -> Optional[redis.Redis]:
    """Get or create a Redis client instance with connection pooling.
    Returns None if Redis is not available (graceful degradation)."""
    global _redis_client, _redis_available

    # If we already know Redis is down, skip reconnect attempts in dev
    if _redis_available is False:
        return None

    if _redis_client is None:
        try:
            _redis_client = redis.from_url(
                settings.REDIS_URL,
                decode_responses=True,
                max_connections=20,
                socket_connect_timeout=2,
                socket_timeout=2,
                retry_on_timeout=False,
            )
            # Test the connection
            _redis_client.ping()
            _redis_available = True
            logger.info("✅ Redis connected successfully")
        except (redis.ConnectionError, redis.TimeoutError, OSError) as e:
            logger.warning(f"⚠️ Redis not available: {e}. Running without Redis (sessions not tracked).")
            _redis_client = None
            _redis_available = False
            return None

    return _redis_client


class TokenBlacklist:
    """
    Server-side token revocation using Redis.
    
    Stores revoked refresh token JTIs with automatic TTL expiry
    so Redis doesn't accumulate stale entries indefinitely.
    Falls back to no-op if Redis is unavailable.
    """

    PREFIX = "token:blacklist:"

    @staticmethod
    def revoke(jti: str, expires_in_seconds: int) -> None:
        """Blacklist a refresh token JTI."""
        client = get_redis_client()
        if client is None:
            return
        try:
            client.setex(
                f"{TokenBlacklist.PREFIX}{jti}",
                expires_in_seconds,
                "revoked",
            )
        except (redis.ConnectionError, redis.TimeoutError):
            logger.warning(f"Redis unavailable: could not revoke token {jti}")

    @staticmethod
    def is_revoked(jti: str) -> bool:
        """Check if a refresh token JTI has been revoked."""
        client = get_redis_client()
        if client is None:
            return False  # Can't check revocation without Redis
        try:
            return client.exists(f"{TokenBlacklist.PREFIX}{jti}") > 0
        except (redis.ConnectionError, redis.TimeoutError):
            return False


class ActiveRefreshTokenStore:
    """
    Tracks active refresh tokens per user for session management.
    Falls back to no-op if Redis is unavailable.
    """

    PREFIX = "user:refresh_tokens:"

    @staticmethod
    def add(user_id: int, jti: str, expires_in_seconds: int) -> None:
        """Register a new refresh token for a user."""
        client = get_redis_client()
        if client is None:
            return
        try:
            key = f"{ActiveRefreshTokenStore.PREFIX}{user_id}"
            client.sadd(key, jti)
            client.expire(key, expires_in_seconds)
        except (redis.ConnectionError, redis.TimeoutError):
            logger.warning(f"Redis unavailable: could not track refresh token for user {user_id}")

    @staticmethod
    def remove(user_id: int, jti: str) -> None:
        """Remove a specific refresh token (single-device logout)."""
        client = get_redis_client()
        if client is None:
            return
        try:
            client.srem(f"{ActiveRefreshTokenStore.PREFIX}{user_id}", jti)
        except (redis.ConnectionError, redis.TimeoutError):
            pass

    @staticmethod
    def revoke_all(user_id: int) -> set:
        """Revoke all refresh tokens for a user (logout from all devices)."""
        client = get_redis_client()
        if client is None:
            return set()
        try:
            key = f"{ActiveRefreshTokenStore.PREFIX}{user_id}"
            jtis = client.smembers(key)
            client.delete(key)
            return jtis
        except (redis.ConnectionError, redis.TimeoutError):
            return set()

    @staticmethod
    def get_active_count(user_id: int) -> int:
        """Count active sessions for a user."""
        client = get_redis_client()
        if client is None:
            return 0
        try:
            return client.scard(f"{ActiveRefreshTokenStore.PREFIX}{user_id}")
        except (redis.ConnectionError, redis.TimeoutError):
            return 0


class FoodCache:
    """
    Caching layer for fast food string lookups and specific item details.
    Falls back to None (cache miss) if Redis is unavailable.
    """
    
    PREFIX_ITEM = "food:item:"
    PREFIX_SEARCH = "food:search:"

    @staticmethod
    def get_item(food_id: int) -> str | None:
        """Get cached food by ID (returns JSON string)."""
        client = get_redis_client()
        if client is None:
            return None
        try:
            return client.get(f"{FoodCache.PREFIX_ITEM}{food_id}")
        except (redis.ConnectionError, redis.TimeoutError):
            return None

    @staticmethod
    def set_item(food_id: int, json_data: str, expires_in_seconds: int = 3600) -> None:
        """Cache serialized food data (default 1 hour TTL)."""
        client = get_redis_client()
        if client is None:
            return
        try:
            client.setex(f"{FoodCache.PREFIX_ITEM}{food_id}", expires_in_seconds, json_data)
        except (redis.ConnectionError, redis.TimeoutError):
            pass

    @staticmethod
    def invalidate_item(food_id: int) -> None:
        """Bust the cache for a specific item (e.g. after update)."""
        client = get_redis_client()
        if client is None:
            return
        try:
            client.delete(f"{FoodCache.PREFIX_ITEM}{food_id}")
        except (redis.ConnectionError, redis.TimeoutError):
            pass

    @staticmethod
    def get_search(query_hash: str) -> str | None:
        """Get cached search results for a specific query hash."""
        client = get_redis_client()
        if client is None:
            return None
        try:
            return client.get(f"{FoodCache.PREFIX_SEARCH}{query_hash}")
        except (redis.ConnectionError, redis.TimeoutError):
            return None

    @staticmethod
    def set_search(query_hash: str, json_data: str, expires_in_seconds: int = 300) -> None:
        """Cache search results (default 5 min TTL due to high variance)."""
        client = get_redis_client()
        if client is None:
            return
        try:
            client.setex(f"{FoodCache.PREFIX_SEARCH}{query_hash}", expires_in_seconds, json_data)
        except (redis.ConnectionError, redis.TimeoutError):
            pass
