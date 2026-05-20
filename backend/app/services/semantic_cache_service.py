# app/services/semantic_cache_service.py
import hashlib
import json
import logging
from typing import Optional, Any
from app.redis.manager import redis_manager

logger = logging.getLogger(__name__)

# Simple L1 In-process cache
L1_CACHE = {}
L1_MAX_SIZE = 1000

class SemanticCacheService:
    """
    FAANG: Multi-layer semantic cache.
    L1: In-memory (ultra-fast)
    L2: Redis (shared across instances)
    """
    
    def __init__(self):
        self.redis = redis_manager.get_async_cache_client()

    def _generate_key(self, tenant_id: str, query: str, model: str) -> str:
        raw = f"{tenant_id}:{model}:{query.strip().lower()}"
        return "semcache:" + hashlib.sha256(raw.encode()).hexdigest()

    async def get(self, tenant_id: str, query: str, model: str) -> Optional[Any]:
        key = self._generate_key(tenant_id, query, model)
        
        # Check L1
        if key in L1_CACHE:
            logger.info(f"L1 Cache Hit: {key}")
            return L1_CACHE[key]
            
        # Check L2 (Redis)
        try:
            data = await self.redis.get(key)
            if data:
                val = json.loads(data)
                # Populate L1
                if len(L1_CACHE) < L1_MAX_SIZE:
                    L1_CACHE[key] = val
                logger.info(f"L2 Cache Hit: {key}")
                return val
        except Exception as e:
            logger.error(f"Redis cache error: {e}")
            
        return None

    async def set(self, tenant_id: str, query: str, model: str, value: Any, ttl: int = 3600):
        key = self._generate_key(tenant_id, query, model)
        
        # Set L1
        if len(L1_CACHE) < L1_MAX_SIZE:
            L1_CACHE[key] = value
            
        try:
            await self.redis.setex(key, ttl, json.dumps(value))
        except Exception as e:
            logger.error(f"Redis cache set error: {e}")

    async def get_cached_embedding(self, query: str) -> Optional[list[float]]:
        key = "embed:" + hashlib.sha256(query.strip().lower().encode()).hexdigest()
        try:
            data = await self.redis.get(key)
            if data:
                return json.loads(data)
        except Exception as e:
            logger.error(f"Redis embedding cache get error: {e}")
        return None

    async def set_cached_embedding(self, query: str, embedding: list[float], ttl: int = 86400):
        key = "embed:" + hashlib.sha256(query.strip().lower().encode()).hexdigest()
        try:
            await self.redis.setex(key, ttl, json.dumps(embedding))
        except Exception as e:
            logger.error(f"Redis embedding cache set error: {e}")

semantic_cache = SemanticCacheService()
