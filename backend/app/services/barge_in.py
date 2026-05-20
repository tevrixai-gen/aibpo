from app.redis.redis_client import redis_client

async def handle_barge_in(call_id: str):
    """
    Clears the TTS queue and stops the AI from speaking when the user interrupts.
    """
    await redis_client.delete(f"call:{call_id}:tts_stream")
