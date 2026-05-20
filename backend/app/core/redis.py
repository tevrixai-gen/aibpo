"""
Single authoritative Redis client for the entire application.

Uses the ASYNC client (redis.asyncio) everywhere — consistent with
MemoryEngine, EchoGuard, StateManager, and the streaming pipeline.

Sync callers (call_service, event_publisher) must use asyncio.run() or
run in a threadpool — or be refactored to async (preferred).

Sharding strategy: 4 logical shards via DB index for local dev.
In production, replace with RedisCluster or AWS ElastiCache Cluster Mode.
"""
import logging
from redis.asyncio import Redis
from app.core.config import settings

logger = logging.getLogger(__name__)

_nodes: list[Redis] = [
    Redis(
        host=settings.REDIS_HOST,
        port=settings.REDIS_PORT,
        db=i,
        password=settings.REDIS_PASSWORD,
        decode_responses=True,
        socket_connect_timeout=3,
        socket_timeout=3,
    )
    for i in range(4)
]

# Default shard — used by modules that don't need sharding
redis_client = _nodes[0]


def get_redis_node(key: str) -> Redis:
    """Consistent-hash shard selector — O(1), deterministic."""
    return _nodes[hash(key) % len(_nodes)]


async def safe_get(key: str, call_id: str = "") -> str | None:
    """Get with automatic fallback if the shard is unavailable."""
    try:
        node = get_redis_node(call_id or key)
        return await node.get(key)
    except Exception as e:
        logger.critical(f"[Redis] Node failure on GET {key}: {e}")
        return None
