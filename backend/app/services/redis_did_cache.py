import json
from app.core.redis import redis_client


class RedisDidCacheService:

    PREFIX = "did_mapping"
    TTL = 300

    @classmethod
    async def set_mapping(cls, phone_number: str, payload: dict):
        key = f"{cls.PREFIX}:{phone_number}"
        await redis_client.set(key, json.dumps(payload), ex=cls.TTL)

    @classmethod
    async def get_mapping(cls, phone_number: str):
        key = f"{cls.PREFIX}:{phone_number}"
        data = await redis_client.get(key)

        if not data:
            return None

        return json.loads(data)