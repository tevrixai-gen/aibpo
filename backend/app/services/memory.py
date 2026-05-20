# services/memory.py

import json
import logging
import redis.asyncio as aioredis
from app.core.config import settings

logger = logging.getLogger(__name__)

# Reusing the existing redis config from settings
redis_url = f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB_LIVE_CALLS}"
redis = aioredis.from_url(redis_url, decode_responses=True)

async def get_memory(call_id: str):
    try:
        data = await redis.get(f"conv:{call_id}")
        return json.loads(data) if data else []
    except Exception as e:
        logger.error(f"Error fetching memory for {call_id}: {str(e)}")
        return []

async def save_memory(call_id: str, memory: list):
    try:
        # Keep only the last 6 turns to manage token costs and context window
        truncated_memory = memory[-6:]
        await redis.set(
            f"conv:{call_id}",
            json.dumps(truncated_memory),
            ex=3600 # 1 hour TTL
        )
    except Exception as e:
        logger.error(f"Error saving memory for {call_id}: {str(e)}")
