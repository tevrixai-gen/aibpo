import asyncio

async def stream_stt(audio_chunks):
    # This simulates connecting to Deepgram using websockets.
    # In a real environment, uncomment the following:
    # import websockets
    # async with websockets.connect("wss://api.deepgram.com/v1/listen?api_key=SECRET") as ws:
    #     for chunk in audio_chunks:
    #         await ws.send(chunk)
    #         response = await ws.recv()
    #         yield response
    
    # Mocking generator for the current offline state
    for chunk in audio_chunks:
        await asyncio.sleep(0.01)
        yield f"transcribed chunk of length {len(chunk)}"
