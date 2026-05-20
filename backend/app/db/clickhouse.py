import clickhouse_connect
from app.core.config import settings
import logging
from concurrent.futures import ThreadPoolExecutor
import asyncio

logger = logging.getLogger(__name__)

_clickhouse_client = None

def get_clickhouse_client():
    global _clickhouse_client
    if _clickhouse_client is not None:
        return _clickhouse_client
    try:
        _clickhouse_client = clickhouse_connect.get_client(
            host=settings.CLICKHOUSE_HOST,
            port=settings.CLICKHOUSE_PORT,
            username=settings.CLICKHOUSE_USER,
            password=settings.CLICKHOUSE_PASSWORD,
            database=settings.CLICKHOUSE_DATABASE
        )
    except Exception as e:
        logger.warning(f"[ClickHouse] Failed to connect on boot: {e}")
        _clickhouse_client = None
    return _clickhouse_client

executor = ThreadPoolExecutor(max_workers=10)

async def run_clickhouse_query(query: str, params: dict = None):
    """Executes a ClickHouse query asynchronously using a thread pool."""
    client = get_clickhouse_client()
    if not client:
        logger.error("[ClickHouse] Cannot run query, client is offline.")
        return None
        
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(
        executor, 
        lambda: client.query(query, parameters=params)
    )