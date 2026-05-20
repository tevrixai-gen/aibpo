import asyncio
from app.redis.redis_client import redis_client

STREAM_STT = "stream:stt"

async def stt_stream_worker():
    while True:
        try:
            messages = await redis_client.xread({STREAM_STT: "$"}, block=5000)
            for stream_name, msgs in messages:
                for message_id, data in msgs:
                    call_id = data.get("call_id")
                    audio_hex = data.get("audio")
                    
                    if not call_id or not audio_hex:
                        continue
                        
                    audio = bytes.fromhex(audio_hex)
                    
                    # Simulate partial STT text generation
                    partials = fake_stream_stt(audio)
                    
                    for part in partials:
                        await redis_client.rpush(f"call:{call_id}:stt_stream", part)
        except Exception as e:
            print(f"STT worker error: {e}")
            await asyncio.sleep(1)

def fake_stream_stt(audio: bytes) -> list:
    # In reality, this yields tokens incrementally from Deepgram/Whisper
    return ["hello", "i want", "loan info"]

if __name__ == "__main__":
    asyncio.run(stt_stream_worker())
