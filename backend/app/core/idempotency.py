from app.redis.redis_client import redis_client
import hashlib
import json

class IdempotencyService:
    @staticmethod
    def generate_key(payload: dict) -> str:
        raw = json.dumps(payload, sort_keys=True).encode()
        return hashlib.sha256(raw).hexdigest()

    @staticmethod
    async def is_duplicate(key: str) -> bool:
        return await redis_client.exists(f"idempotency:{key}")

    @staticmethod
    async def store(key: str, response: str, ex=3600):
        await redis_client.set(
            f"idempotency:{key}",
            response,
            ex=ex
        )