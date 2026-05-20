import logging
from app.redis.redis_client import redis_client

logger = logging.getLogger(__name__)

MAX_CONNECTIONS = 1000

class ConnectionGuard:
    @staticmethod
    async def allow_connection() -> bool:
        """
        Check if the active connection count allows for a new connection.
        Using Redis to track cluster-wide connections.
        """
        active_calls = await redis_client.get("active_call_count")
        active_calls = int(active_calls) if active_calls else 0
        
        if active_calls >= MAX_CONNECTIONS:
            logger.critical(f"CONNECTION REJECTED: {active_calls} >= {MAX_CONNECTIONS}")
            return False
            
        return True

    @staticmethod
    async def increment():
        await redis_client.incr("active_call_count")

    @staticmethod
    async def decrement():
        await redis_client.decr("active_call_count")
