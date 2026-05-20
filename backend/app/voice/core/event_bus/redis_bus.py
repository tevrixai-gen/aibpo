"""
app/voice/core/event_bus/redis_bus.py
=======================================
Redis Pub/Sub Event Bus — Real-Time Pipeline Message Passing

All pipeline stages communicate through this bus:
  audio_stream  → STT worker receives raw audio
  stt_out       → LLM worker receives transcript
  llm_out       → TTS worker receives response text
  audio_out     → Gateway sends synthesized audio to caller
  stop_playback → Barge-in signal interrupts TTS mid-stream

Design:
  - Zero-copy where possible (hex encoding for binary)
  - Channel-per-call-id for isolation (no cross-call bleed)
  - Sub-millisecond pub/sub latency on local Redis
"""

import asyncio
import json
import logging
from typing import AsyncIterator, Optional

import redis.asyncio as aioredis

logger = logging.getLogger(__name__)


class EventBus:
    """
    Async Redis pub/sub bus.
    One instance per WebSocket connection (per active call).
    """

    def __init__(self, url: str = "redis://localhost:6379/0"):
        self._url    = url
        self._redis: Optional[aioredis.Redis] = None
        self._pubsub: Optional[aioredis.client.PubSub] = None

    async def connect(self) -> None:
        self._redis = aioredis.from_url(
            self._url,
            encoding="utf-8",
            decode_responses=False,
            socket_timeout=2,
            socket_connect_timeout=2,
            max_connections=100,
        )
        self._pubsub = self._redis.pubsub()
        logger.debug(f"[EventBus] Connected to {self._url}")

    async def publish(self, channel: str, data: dict) -> None:
        """Publish a JSON message to a channel. Non-blocking."""
        if not self._redis:
            logger.warning("[EventBus] Not connected — cannot publish")
            return
        try:
            payload = json.dumps(data)
            await self._redis.publish(channel, payload)
        except Exception as e:
            logger.error(f"[EventBus] Publish error on {channel}: {e}")

    async def subscribe(self, channel: str) -> AsyncIterator[dict]:
        """
        Subscribe to a channel and yield parsed messages.
        Yields forever until connection drops or task is cancelled.
        """
        if not self._pubsub:
            logger.warning("[EventBus] Not connected — cannot subscribe")
            return

        await self._pubsub.subscribe(channel)
        try:
            async for raw in self._pubsub.listen():
                if raw["type"] != "message":
                    continue
                try:
                    data = raw.get("data", b"{}")
                    if isinstance(data, bytes):
                        data = data.decode("utf-8")
                    yield json.loads(data)
                except (json.JSONDecodeError, UnicodeDecodeError) as e:
                    logger.warning(f"[EventBus] Bad message on {channel}: {e}")
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"[EventBus] Subscribe error on {channel}: {e}")
        finally:
            try:
                await self._pubsub.unsubscribe(channel)
            except Exception:
                pass

    async def close(self) -> None:
        try:
            if self._pubsub:
                await self._pubsub.close()
            if self._redis:
                await self._redis.aclose()
        except Exception as e:
            logger.debug(f"[EventBus] Close error (non-critical): {e}")
