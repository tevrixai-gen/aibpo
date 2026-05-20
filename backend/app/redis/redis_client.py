"""
Shim: app/redis/redis_client.py → delegates to app.core.redis
Keeps backward-compatibility for all existing imports.
"""
from app.core.redis import redis_client, get_redis_node, safe_get  # noqa: F401