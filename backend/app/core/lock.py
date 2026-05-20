from app.redis.redis_client import redis_client

class DistributedLock:
    @staticmethod
    async def acquire(key: str, expire_seconds: int = 10) -> bool:
        # SET with NX (not exists) flag acts as a lock
        result = await redis_client.set(key, "1", nx=True, ex=expire_seconds)
        return bool(result)

    @staticmethod
    async def release(key: str):
        await redis_client.delete(key)
