"""Cache service for Redis operations."""

import redis.asyncio as redis
import json
import logging
from typing import Optional, Any
from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

redis_client: Optional[redis.Redis] = None


async def init_redis():
    """Initialize Redis connection."""
    global redis_client
    try:
        redis_client = await redis.from_url(settings.REDIS_URL, decode_responses=True)
        await redis_client.ping()
        logger.info("Redis connected")
    except Exception as e:
        logger.error(f"Redis connection failed: {e}")
        redis_client = None


async def close_redis():
    """Close Redis connection."""
    global redis_client
    if redis_client:
        await redis_client.close()
        logger.info("Redis closed")


class CacheService:
    """Redis cache operations."""

    @staticmethod
    async def get(key: str) -> Optional[Any]:
        """Get value from cache."""
        if not redis_client:
            return None
        try:
            value = await redis_client.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.warning(f"Cache get failed for {key}: {e}")
            return None

    @staticmethod
    async def set(key: str, value: Any, ttl: int = settings.PREDICTION_CACHE_TTL) -> bool:
        """Set value in cache with TTL."""
        if not redis_client:
            return False
        try:
            await redis_client.setex(key, ttl, json.dumps(value))
            return True
        except Exception as e:
            logger.warning(f"Cache set failed for {key}: {e}")
            return False

    @staticmethod
    async def delete(key: str) -> bool:
        """Delete value from cache."""
        if not redis_client:
            return False
        try:
            await redis_client.delete(key)
            return True
        except Exception as e:
            logger.warning(f"Cache delete failed for {key}: {e}")
            return False

    @staticmethod
    async def increment(key: str, amount: int = 1) -> Optional[int]:
        """Increment counter in cache."""
        if not redis_client:
            return None
        try:
            return await redis_client.incrby(key, amount)
        except Exception as e:
            logger.warning(f"Cache increment failed for {key}: {e}")
            return None

    @staticmethod
    async def health_check() -> bool:
        """Check Redis connection health."""
        if not redis_client:
            return False
        try:
            await redis_client.ping()
            return True
        except Exception as e:
            logger.error(f"Redis health check failed: {e}")
            return False
