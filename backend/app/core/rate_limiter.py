import time
from app.redis.redis_client import redis_client

class RateLimiter:
    @staticmethod
    async def allow(tenant_id: str, limit: int = 100) -> bool:
        key = f"rate:{tenant_id}:{int(time.time())}"
        
        count = await redis_client.incr(key)
        await redis_client.expire(key, 1)
        
        return count <= limit
