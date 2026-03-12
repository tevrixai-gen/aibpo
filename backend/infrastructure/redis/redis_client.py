import redis.asyncio as redis
import json
import logging
from typing import Optional, Any
from core.config import settings

logger = logging.getLogger(__name__)

class RedisClient:
    """
    High-performance Redis client for state storage and profile caching.
    """
    def __init__(self):
        self.host = settings.REDIS_HOST
        self.port = settings.REDIS_PORT
        self.db = settings.REDIS_DB
        self._redis: Optional[redis.Redis] = None

    async def connect(self):
        if not self._redis:
            self._redis = redis.Redis(
                host=self.host, 
                port=self.port, 
                db=self.db, 
                decode_responses=True
            )
            logger.info("Connected to Redis")

    async def get(self, key: str) -> Optional[str]:
        await self.connect()
        return await self._redis.get(key)

    async def set(self, key: str, value: Any, expire_seconds: int = 3600):
        await self.connect()
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        await self._redis.set(key, value, ex=expire_seconds)

    async def delete(self, key: str):
        await self.connect()
        await self._redis.delete(key)

redis_client = RedisClient()
