"""
ClickHouse client — lazy-initialised so app starts even if CH is down.
Uses clickhouse_driver (native TCP port 9000) — NOT the HTTP port 8123.
"""
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

_client = None


def get_clickhouse_client():
    """Lazy singleton — returns None gracefully if CH is unavailable."""
    global _client
    if _client is not None:
        return _client
    try:
        from clickhouse_driver import Client
        _client = Client(
            host=settings.CLICKHOUSE_HOST,
            port=settings.CLICKHOUSE_PORT,       # 9000 TCP
            user=settings.CLICKHOUSE_USER,
            password=settings.CLICKHOUSE_PASSWORD,
            database=settings.CLICKHOUSE_DATABASE,
            connect_timeout=5,
            send_receive_timeout=30,
        )
        logger.info("[ClickHouse] Connected successfully.")
    except Exception as e:
        logger.error(f"[ClickHouse] Connection failed: {e}")
        _client = None
    return _client


# Convenience alias used by clickhouse_writer.py
clickhouse_client = None  # Will be None until first call to get_clickhouse_client()
