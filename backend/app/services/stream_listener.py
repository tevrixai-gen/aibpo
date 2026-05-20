import asyncio
from app.streaming.stt_stream import stream_stt
from app.streaming.llm_stream import stream_llm
from app.streaming.tts_stream import stream_tts
from app.redis.redis_client import redis_client

async def stream_audio(ws, call_id: str):
    print(f"Starting true API stream listener for call: {call_id}")
    
    # We will buffer audio chunks from redis to feed into the generator chain
    async def get_audio_chunks():
        while True:
            audio = await redis_client.lpop(f"call:{call_id}:stt_stream_queue")
            if audio:
                if isinstance(audio, str):
                    yield audio.encode()
                else:
                    yield audio
            else:
                await asyncio.sleep(0.01)

    try:
        # Chain the generators: STT -> LLM -> TTS -> WebSocket
        async for text_part in stream_stt(get_audio_chunks()):
            async for token in stream_llm(text_part):
                # Pass the token as a single item generator to TTS
                async def single_token_gen(t):
                    yield t
                
                async for audio_chunk in stream_tts(single_token_gen(token)):
                    await ws.send_bytes(audio_chunk)
    except Exception as e:
        print(f"True Stream listener error: {e}")
        await asyncio.sleep(0.1)

