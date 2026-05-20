import asyncio
from app.redis.redis_client import redis_client

async def tts_stream_worker(call_id: str):
    print(f"Starting TTS stream worker for {call_id}")
    while True:
        try:
            token = await redis_client.lpop(f"call:{call_id}:llm_stream")
            
            if not token:
                await asyncio.sleep(0.01)
                continue
                
            audio_chunk = fake_tts(token)
            
            await redis_client.rpush(f"call:{call_id}:tts_stream", audio_chunk)
        except Exception as e:
            print(f"TTS worker error: {e}")
            await asyncio.sleep(1)

def fake_tts(token: str) -> bytes:
    # In reality, this streams bytes from ElevenLabs or similar
    return token.encode()

if __name__ == "__main__":
    asyncio.run(tts_stream_worker("call_1"))
