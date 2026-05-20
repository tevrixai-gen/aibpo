from app.core.redis import redis_client

def check_rate_limit(company_id: str, limit: int = 100, window_seconds: int = 60) -> bool:
    """
    Check if a company has exceeded their rate limit.
    Returns True if allowed, False if blocked.
    """
    if not redis_client:
        return True # Fail open if Redis is down
        
    key = f"rate:{company_id}"
    
    count = redis_client.incr(key)
    
    if count == 1:
        redis_client.expire(key, window_seconds)
        
    if count > limit:
        return False
        
    return True
