from app.redis.redis_client import redis_client

async def check_queue(call_id: str) -> bool:
    """
    Prevents overload by checking the STT stream size.
    Returns True if safe to push, False if overloaded.
    """
    size = await redis_client.llen(f"call:{call_id}:stt_stream")
    
    if size > 100:
        return False
        
    return True
