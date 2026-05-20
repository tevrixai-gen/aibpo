import json


class KnowledgeCacheService:

    @staticmethod
    async def build_search_cache_key(namespace: str, query: str):
        return f"knowledge_search:{namespace}:{query}"

    @staticmethod
    async def get_cached_search(redis_client, cache_key: str):
        cached = await redis_client.get(cache_key)

        if not cached:
            return None

        return json.loads(cached)

    @staticmethod
    async def set_cached_search(redis_client, cache_key: str, payload: dict):
        await redis_client.set(
            cache_key,
            json.dumps(payload),
            ex=300
        )