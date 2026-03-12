from fastapi import Request, HTTPException
import time
from typing import Dict
from infrastructure.redis.redis_client import redis_client
import logging

logger = logging.getLogger(__name__)

class RateLimiter:
    """
    Simple Redis-based rate limiter per API key / Tenant.
    """
    def __init__(self, requests_per_minute: int = 600):
        self.requests_per_minute = requests_per_minute

    async def check_rate_limit(self, identifier: str):
        """
        Increments a rolling counter in Redis and checks against the limit.
        """
        # In a production system, this would use a sliding window or token bucket.
        # Here we use a simple windowed counter.
        current_minute = int(time.time() / 60)
        key = f"rate_limit:{identifier}:{current_minute}"
        
        try:
            current_count_str = await redis_client.get(key)
            current_count = int(current_count_str) if current_count_str else 0
            
            if current_count >= self.requests_per_minute:
                logger.warning(f"Rate limit exceeded for {identifier}")
                raise HTTPException(status_code=429, detail="Too many requests. Please try again later.")
            
            await redis_client.set(key, current_count + 1, expire_seconds=60)
        except Exception as e:
            # Fallback if Redis is down (fail-open or fail-closed as per policy)
            logger.error(f"Rate Limiter Error: {e}")
            pass

rate_limiter = RateLimiter()
