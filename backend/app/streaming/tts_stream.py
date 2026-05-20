import asyncio

async def stream_tts(text_chunks):
    # Normally this would hit ElevenLabs streaming endpoint
    async for chunk in text_chunks:
        await asyncio.sleep(0.01)
        yield chunk.encode()
