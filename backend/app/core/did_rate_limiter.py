import logging
from app.redis.redis_client import redis_client

logger = logging.getLogger(__name__)

MAX_CHANNELS = 4

# Atomic LUA script to prevent race conditions during rapid outbound campaign dialing
LUA_SCRIPT = """
local key = KEYS[1]
local limit = tonumber(ARGV[1])

local current = redis.call("GET", key)

if current and tonumber(current) >= limit then
    return 0
end

redis.call("INCR", key)
redis.call("EXPIRE", key, 60)

return 1
"""

class DIDLimiter:
    @staticmethod
    async def acquire(did: str) -> bool:
        key = f"did:{did}:active"
        # eval takes: script, num_keys, *keys_and_args
        result = await redis_client.eval(LUA_SCRIPT, 1, key, MAX_CHANNELS)
        return result == 1

    @staticmethod
    async def release(did: str):
        await redis_client.decr(f"did:{did}:active")
