import json
import logging
from app.redis.redis_client import redis_client

logger = logging.getLogger(__name__)

class StateManager:
    """
    Manages structured state extraction across conversation turns.
    """
    @staticmethod
    async def get(call_id: str) -> dict:
        data = await redis_client.get(f"call:{call_id}:state")
        return json.loads(data) if data else {}

    @staticmethod
    async def update(call_id: str, new_data: dict) -> dict:
        state = await StateManager.get(call_id)
        state.update(new_data)
        
        await redis_client.set(f"call:{call_id}:state", json.dumps(state), ex=3600)
        logger.debug(f"Updated State for Call {call_id}: {state}")
        
        return state
