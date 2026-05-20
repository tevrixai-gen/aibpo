import logging
from app.redis.redis_client import redis_client

logger = logging.getLogger(__name__)

class DedupService:
    @staticmethod
    async def is_processed(task_id: str) -> bool:
        exists = await redis_client.exists(f"task:{task_id}")
        if exists:
            logger.warning(f"Duplicate task rejected: {task_id}")
        return exists

    @staticmethod
    async def mark_processed(task_id: str):
        await redis_client.set(f"task:{task_id}", "1", ex=3600)
