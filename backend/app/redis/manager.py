import redis
from redis.asyncio import Redis as AsyncRedis

from app.core.config import settings


class RedisManager:
    _cache_client = None
    _queue_client = None
    _live_call_client = None
    _rate_limit_client = None
    _analytics_client = None
    _lock_client = None

    # Async Clients
    _async_cache_client = None

    @classmethod
    def get_cache_client(cls):
        if cls._cache_client is None:
            cls._cache_client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                password=settings.REDIS_PASSWORD,
                db=settings.REDIS_DB_CACHE,
                decode_responses=True,
                socket_timeout=3,
                socket_connect_timeout=3,
                max_connections=200
            )
        return cls._cache_client

    @classmethod
    def get_async_cache_client(cls) -> AsyncRedis:
        if cls._async_cache_client is None:
            cls._async_cache_client = AsyncRedis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                password=settings.REDIS_PASSWORD,
                db=settings.REDIS_DB_CACHE,
                decode_responses=True,
                socket_timeout=3,
                socket_connect_timeout=3,
                max_connections=200
            )
        return cls._async_cache_client

    @classmethod
    def get_queue_client(cls):
        if cls._queue_client is None:
            cls._queue_client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                password=settings.REDIS_PASSWORD,
                db=settings.REDIS_DB_QUEUE,
                decode_responses=True,
                socket_timeout=3,
                socket_connect_timeout=3,
                max_connections=500
            )
        return cls._queue_client

    @classmethod
    def get_live_call_client(cls):
        if cls._live_call_client is None:
            cls._live_call_client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                password=settings.REDIS_PASSWORD,
                db=settings.REDIS_DB_LIVE_CALLS,
                decode_responses=True,
                socket_timeout=2,
                socket_connect_timeout=2,
                max_connections=1000
            )
        return cls._live_call_client

    @classmethod
    def get_rate_limit_client(cls):
        if cls._rate_limit_client is None:
            cls._rate_limit_client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                password=settings.REDIS_PASSWORD,
                db=settings.REDIS_DB_RATE_LIMIT,
                decode_responses=True,
                socket_timeout=2,
                socket_connect_timeout=2,
                max_connections=100
            )
        return cls._rate_limit_client

    @classmethod
    def get_analytics_client(cls):
        if cls._analytics_client is None:
            cls._analytics_client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                password=settings.REDIS_PASSWORD,
                db=settings.REDIS_DB_ANALYTICS,
                decode_responses=True,
                socket_timeout=5,
                socket_connect_timeout=5,
                max_connections=200
            )
        return cls._analytics_client

    @classmethod
    def get_lock_client(cls):
        if cls._lock_client is None:
            cls._lock_client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                password=settings.REDIS_PASSWORD,
                db=settings.REDIS_DB_LOCKS,
                decode_responses=True,
                socket_timeout=2,
                socket_connect_timeout=2,
                max_connections=50
            )
        return cls._lock_client


redis_manager = RedisManager()