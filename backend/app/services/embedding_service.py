# services/embedding_service.py

import json
import hashlib
from typing import List
from openai import AsyncOpenAI
from app.core.config import settings
from redis.asyncio import Redis as AsyncRedis

class EmbeddingService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.redis = AsyncRedis(host=settings.REDIS_HOST, port=settings.REDIS_PORT, db=settings.REDIS_DB_CACHE)
        self.model = settings.OPENAI_EMBEDDING_MODEL

    def _get_cache_key(self, text: str) -> str:
        text_hash = hashlib.md5(text.encode()).hexdigest()
        return f"emb:{self.model}:{text_hash}"

    async def get_embedding(self, text: str) -> List[float]:
        """FAANG: Get embedding with Redis caching to save cost and reduce latency."""
        cache_key = self._get_cache_key(text)
        
        # Check cache
        cached = await self.redis.get(cache_key)
        if cached:
            return json.loads(cached)
            
        # Call OpenAI
        response = await self.client.embeddings.create(
            input=text,
            model=self.model
        )
        embedding = response.data[0].embedding
        
        # Cache for 24h
        await self.redis.set(cache_key, json.dumps(embedding), ex=86400)
        
        return embedding

embedding_service = EmbeddingService()