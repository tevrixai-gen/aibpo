import hashlib
import logging
from app.core.redis import redis_client

logger = logging.getLogger(__name__)

def early_cut(s: str, n: int = 140) -> str:
    return s[:n]  # speakable length

async def get_semantic_cache(company_id: str, query: str) -> str | None:
    key = f"semcache:{company_id}:{hashlib.md5(query.lower().encode()).hexdigest()}"
    try:
        cached = await redis_client.get(key)
        if cached:
            return cached.decode('utf-8') if isinstance(cached, bytes) else cached
    except Exception as e:
        logger.warning(f"Cache get error: {e}")
    return None

async def set_semantic_cache(company_id: str, query: str, response: str, ttl: int = 3600):
    key = f"semcache:{company_id}:{hashlib.md5(query.lower().encode()).hexdigest()}"
    try:
        await redis_client.setex(key, ttl, response)
    except Exception as e:
        logger.warning(f"Cache set error: {e}")
