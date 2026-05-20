"""
MemoryEngine — two-layer conversation memory.
Short-term : Redis  (last 10 turns, TTL = call duration + buffer)
Long-term  : Vector DB RAG (future — pluggable)
"""
import logging
from app.core.redis import redis_client   # async client

logger = logging.getLogger(__name__)

_SHORT_MEMORY_TTL = 7200   # 2 hours — matches ACTIVE_CALL_TTL


class MemoryEngine:

    @staticmethod
    async def add_interaction(call_id: str, role: str, text: str):
        """Append a turn to short-term memory. Keep last 10 turns only."""
        key = f"call:{call_id}:short_memory"
        interaction = f"{role}: {text}"
        await redis_client.rpush(key, interaction)
        await redis_client.ltrim(key, -10, -1)
        await redis_client.expire(key, _SHORT_MEMORY_TTL)

    @staticmethod
    async def get_short_memory(call_id: str) -> str:
        """Return conversation history as a single string."""
        key = f"call:{call_id}:short_memory"
        history = await redis_client.lrange(key, 0, -1)
        if not history:
            return ""
        # decode_responses=True means items are already str, not bytes
        return "\n".join(history)

    @staticmethod
    async def build_context(call_id: str, user_text: str) -> str:
        """Build the full LLM context string."""
        short_memory = await MemoryEngine.get_short_memory(call_id)
        # Long memory via RAG — placeholder
        long_memory = ""
        return (
            "CONVERSATION HISTORY (last 10 turns):\n"
            f"{short_memory}\n\n"
            "RELEVANT KNOWLEDGE:\n"
            f"{long_memory}"
        )

    @staticmethod
    async def clear(call_id: str):
        """Delete memory on call end to free Redis RAM."""
        await redis_client.delete(f"call:{call_id}:short_memory")
        await redis_client.delete(f"call:{call_id}:state")
        await redis_client.delete(f"call:{call_id}:tts_until")
