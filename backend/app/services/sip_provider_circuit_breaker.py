import time
from app.core.redis import redis_client


class SipProviderCircuitBreaker:

    FAILURE_THRESHOLD = 5
    OPEN_TIMEOUT = 60

    @classmethod
    async def is_open(cls, provider_id: str):
        key = f"circuit_breaker:{provider_id}"
        return await redis_client.get(key)

    @classmethod
    async def record_failure(cls, provider_id: str):
        failure_key = f"provider_failures:{provider_id}"
        failures = await redis_client.incr(failure_key)

        if failures >= cls.FAILURE_THRESHOLD:
            breaker_key = f"circuit_breaker:{provider_id}"
            await redis_client.set(breaker_key, "open", ex=cls.OPEN_TIMEOUT)

    @classmethod
    async def reset(cls, provider_id: str):
        await redis_client.delete(f"provider_failures:{provider_id}")
        await redis_client.delete(f"circuit_breaker:{provider_id}")