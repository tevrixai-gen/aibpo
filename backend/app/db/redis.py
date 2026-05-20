import redis.asyncio as redis
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# High-Performance Async Redis Client with Connection Pooling
# Using hiredis for faster parsing when available
pool = redis.ConnectionPool(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    password=settings.REDIS_PASSWORD,
    db=settings.REDIS_DB,
    max_connections=settings.REDIS_MAX_CONNECTIONS if hasattr(settings, 'REDIS_MAX_CONNECTIONS') else 100,
    decode_responses=True
)

redis_client = redis.Redis(connection_pool=pool)

async def get_redis():
    """Dependency for async redis access."""
    return redis_client

async def close_redis():
    """Graceful shutdown of redis connection pool."""
    await pool.disconnect()