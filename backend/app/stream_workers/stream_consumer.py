"""
Async Kafka consumer worker.
Reads `call_events` → routes by event_type → batch-inserts to ClickHouse.
Run with: python -m app.stream_workers.stream_consumer
"""
import asyncio
import logging
import os

from app.kafka.consumer import make_consumer
from app.workers.clickhouse_writer import batch_insert_events, batch_insert_ai_logs
from app.core.config import settings

logger = logging.getLogger(__name__)

BATCH_SIZE = 1000
FLUSH_INTERVAL = 5.0   # seconds


class StreamConsumer:
    def __init__(self):
        self._batch: list[dict] = []
        self._last_flush: float = 0.0
        self._consumer = None

    async def start(self):
        logger.info("[Consumer] Starting…")
        self._consumer = make_consumer(["call_events", "ai_logs"], "stream-workers")

        try:
            await self._consumer.start()
        except Exception as e:
            logger.warning("[Consumer] Kafka unavailable: %s — idle.", e)
            return

        self._last_flush = asyncio.get_running_loop().time()

        try:
            async for msg in self._consumer:
                await self._handle(msg.value)
                await self._consumer.commit()
        finally:
            await self._drain()
            await self._consumer.stop()
            logger.info("[Consumer] Stopped.")

    async def _handle(self, data: dict):
        event_type = data.get("event_type", "")

        if event_type == "call_ended":
            await self._on_call_ended(data)
        elif event_type == "COST_TRACK":
            self._log_cost(data)
        elif event_type == "ai_log":
            await self._on_ai_log(data)

        self._batch.append(data)

        loop = asyncio.get_running_loop()
        since_flush = loop.time() - self._last_flush
        if len(self._batch) >= BATCH_SIZE or since_flush >= FLUSH_INTERVAL:
            await self._drain()

    async def _drain(self):
        if not self._batch:
            return
        count = len(self._batch)
        loop = asyncio.get_running_loop()
        # Run sync CH driver in thread-pool to avoid blocking event loop
        await loop.run_in_executor(None, batch_insert_events, list(self._batch))
        self._batch.clear()
        self._last_flush = loop.time()
        logger.info("[Consumer] Flushed %d events to ClickHouse", count)

    async def _on_call_ended(self, data: dict):
        call_id = data.get("call_id")
        transcript = data.get("transcript", "")
        if not call_id:
            return
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(None, _persist_transcript, call_id, transcript)

    async def _on_ai_log(self, data: dict):
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(None, batch_insert_ai_logs, [data])

    def _log_cost(self, data: dict):
        payload = data.get("payload", {})
        logger.info("[Consumer] cost_track call=%s cost=$%.4f", data.get("call_id"), payload.get("cost", 0))


def _persist_transcript(call_id: str, transcript: str):
    """Sync helper — updates calls.transcript JSONB column."""
    try:
        from app.core.database import SessionLocal
        from app.models.call import Call
        db = SessionLocal()
        call = db.query(Call).filter(Call.id == call_id).first()
        if call:
            call.transcript = {"full": transcript}
            db.commit()
        db.close()
    except Exception as e:
        logger.error("[Consumer] _persist_transcript failed: %s", e)


if __name__ == "__main__":
    from app.core.logging import setup_logging
    setup_logging()
    asyncio.run(StreamConsumer().start())
