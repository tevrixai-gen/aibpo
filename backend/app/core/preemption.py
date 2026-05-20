import logging
from app.redis.redis_client import redis_client

logger = logging.getLogger(__name__)

class PreemptionService:
    @staticmethod
    async def is_vip(call_data: dict) -> bool:
        # e.g. check if SLA tier is Enterprise
        return call_data.get("tier") == "enterprise"

    @staticmethod
    async def preempt():
        """
        Cancels low-priority background jobs or clears low-priority queues
        to make room for VIP calls immediately.
        """
        logger.warning("PREEMPTION TRIGGERED: Making room for VIP call.")
        # In a real cluster, you would drop items from the standard queue
        # or send a signal to workers to abandon low priority tasks.
        # e.g., await redis_client.lpop("low_priority_queue", count=10)
        pass
