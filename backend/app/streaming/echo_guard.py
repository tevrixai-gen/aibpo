"""
EchoGuard — prevents STT from picking up the AI's own TTS output.
Uses async Redis (app.core.redis).
"""
import time
import logging
from app.core.redis import redis_client

logger = logging.getLogger(__name__)

_TTS_KEY_TTL = 10   # seconds — safety expiry


class EchoGuard:

    @staticmethod
    async def mark_tts(call_id: str, duration_ms: int):
        """Record that TTS will be speaking for `duration_ms` milliseconds."""
        until_ms = int(time.time() * 1000) + duration_ms
        await redis_client.set(
            f"call:{call_id}:tts_until",
            str(until_ms),
            ex=_TTS_KEY_TTL,
        )

    @staticmethod
    async def can_process_stt(call_id: str) -> bool:
        """Returns True if TTS is NOT currently speaking."""
        try:
            raw = await redis_client.get(f"call:{call_id}:tts_until")
            if not raw:
                return True
            return int(time.time() * 1000) > int(raw)
        except Exception as e:
            logger.warning("[EchoGuard] Redis error: %s — allowing STT", e)
            return True   # fail-open: don't block the call
