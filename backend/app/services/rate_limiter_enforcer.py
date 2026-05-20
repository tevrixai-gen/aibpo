# app/services/rate_limiter_enforcer.py
import logging
import time
from app.redis.manager import redis_manager

logger = logging.getLogger(__name__)

class RateLimiterEnforcer:
    """
    FAANG: Tenant-level rate limiting using Redis.
    Protects the system from noisy neighbors and abuse.
    """
    
    def __init__(self):
        self.redis = redis_manager.get_async_cache_client()

    async def is_allowed(self, tenant_id: str, limit: int = 100, window_seconds: int = 60) -> bool:
        """
        Check if the request is allowed for the given tenant.
        Uses a sliding window or simple counter.
        """
        key = f"ratelimit:{tenant_id}:{int(time.time() // window_seconds)}"
        
        try:
            count = await self.redis.incr(key)
            if count == 1:
                await self.redis.expire(key, window_seconds + 10) # 10s buffer
                
            if count > limit:
                logger.warning(f"Rate limit exceeded for tenant {tenant_id}: {count}/{limit}")
                return False
            return True
        except Exception as e:
            logger.error(f"Rate limit check failed: {e}")
            return True # Fail open to avoid blocking traffic on Redis failure

rate_limiter_enforcer = RateLimiterEnforcer()
