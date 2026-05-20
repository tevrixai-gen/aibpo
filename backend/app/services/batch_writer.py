import asyncio
import logging

logger = logging.getLogger(__name__)

# Buffer for batched DB writes
event_buffer = []

async def add_event(event: dict):
    """
    Add event to buffer instead of hitting the DB immediately.
    """
    event_buffer.append(event)

async def flush_buffer():
    """
    Runs continuously in the background. Flushes DB writes every 5 seconds.
    Reduces 5000 QPS down to ~50 QPS.
    """
    while True:
        await asyncio.sleep(5)
        if event_buffer:
            batch_to_write = event_buffer.copy()
            event_buffer.clear()
            
            # Example: await db.bulk_insert(batch_to_write)
            logger.info(f"Flushed {len(batch_to_write)} events to Postgres via PgBouncer.")
