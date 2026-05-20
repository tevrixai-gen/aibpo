"""
app/telephony/worker_dispatcher.py
====================================
AI Worker Pool Dispatcher

Consumes 'ai_worker_dispatch' Kafka topic.
Spawns AIWorker instances in asyncio tasks — one per call.
Designed to run as a standalone process (separate from FastAPI).

Usage:
  python -m app.telephony.worker_dispatcher
  
Or via Docker:
  docker-compose up ai-worker
"""

import asyncio
import json
import logging
import os
import signal

import os
from aiokafka import AIOKafkaConsumer

from app.core.config import settings

# Choose worker class via env var (default: ultra for sub-500ms)
WORKER_CLASS = os.getenv("AI_WORKER_CLASS", "ultra")
if WORKER_CLASS == "ultra":
    from app.telephony.ultra_ai_worker import UltraAIWorker as WorkerClass
else:
    from app.telephony.ai_worker import AIWorker as WorkerClass

logger = logging.getLogger(__name__)

TOPIC          = "ai_worker_dispatch"
GROUP_ID       = "ai-worker-pool"
MAX_CONCURRENT = int(os.getenv("MAX_CONCURRENT_CALLS", 100))


class WorkerDispatcher:
    """
    Kafka consumer that dispatches AIWorker instances.
    Each call gets its own asyncio task — no blocking.
    Semaphore enforces MAX_CONCURRENT limit (backpressure).
    """

    def __init__(self):
        self._semaphore   = asyncio.Semaphore(MAX_CONCURRENT)
        self._active_tasks: dict[str, asyncio.Task] = {}
        self._running     = True
        self._consumer: AIOKafkaConsumer = None

    async def start(self):
        logger.info(f"[Dispatcher] Starting — max_concurrent={MAX_CONCURRENT}")

        self._consumer = AIOKafkaConsumer(
            TOPIC,
            bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
            group_id=GROUP_ID,
            auto_offset_reset="latest",
            value_deserializer=lambda b: json.loads(b.decode()),
            max_poll_records=10,
        )
        await self._consumer.start()
        logger.info(f"[Dispatcher] Kafka consumer ready on topic={TOPIC}")

        try:
            await self._consume_loop()
        finally:
            await self._consumer.stop()
            logger.info("[Dispatcher] Consumer stopped")

    async def _consume_loop(self):
        async for msg in self._consumer:
            if not self._running:
                break
            payload = msg.value
            event   = payload.get("event")
            call_id = payload.get("call_id")

            if event == "join_room" and call_id:
                asyncio.create_task(self._launch_worker(call_id, payload))
            elif event == "stop_worker" and call_id:
                await self._stop_worker(call_id)

    async def _launch_worker(self, call_id: str, payload: dict):
        """Acquire semaphore slot and start AI worker task."""
        async with self._semaphore:
            logger.info(f"[Dispatcher] Launching AIWorker for call_id={call_id}")
            worker = WorkerClass(
                call_id=call_id,
                company_id=payload.get("meta", {}).get("company_id", ""),
                meta=payload.get("meta", {}),
            )

            # Create a dummy audio stream (LiveKit would provide real one)
            # In production: wire LiveKit SDK audio track here
            audio_stream = self._create_audio_stream(call_id, payload)

            task = asyncio.create_task(
                worker.start(audio_stream),
                name=f"worker-{call_id}",
            )
            self._active_tasks[call_id] = task

            try:
                await task
            except asyncio.CancelledError:
                pass
            except Exception as e:
                logger.error(f"[Dispatcher] Worker error for {call_id}: {e}", exc_info=True)
            finally:
                self._active_tasks.pop(call_id, None)
                logger.info(f"[Dispatcher] Worker done for call_id={call_id}")

    async def _stop_worker(self, call_id: str):
        task = self._active_tasks.get(call_id)
        if task and not task.done():
            task.cancel()
            logger.info(f"[Dispatcher] Cancelled worker for call_id={call_id}")

    async def _create_audio_stream(self, call_id: str, payload: dict):
        """
        Bridge Redis pub/sub audio stream to AIWorker.
        In production: replace with LiveKit SDK audio track iterator.
        """
        from app.voice.core.event_bus.redis_bus import EventBus
        bus = EventBus(url=settings.REDIS_URL if hasattr(settings, "REDIS_URL") else "redis://localhost:6379/0")
        await bus.connect()
        async for msg in bus.subscribe("audio_stream"):
            if msg.get("session_id") == call_id:
                audio_hex = msg.get("audio", "")
                if audio_hex:
                    yield bytes.fromhex(audio_hex)

    def shutdown(self):
        self._running = False
        for task in self._active_tasks.values():
            task.cancel()


async def main():
    dispatcher = WorkerDispatcher()

    loop = asyncio.get_running_loop()
    for sig in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(sig, dispatcher.shutdown)

    await dispatcher.start()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
