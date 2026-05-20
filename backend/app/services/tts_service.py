import httpx
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

DEEPGRAM_API_KEY = settings.DEEPGRAM_API_KEY

async def tts_stream(text: str):
    """
    Text-to-Speech using Deepgram Aura.
    Yields audio chunks directly to the websocket as they are downloaded.
    """
    if not text or not text.strip():
        return
        
    if not DEEPGRAM_API_KEY:
        logger.warning("[TTS] DEEPGRAM_API_KEY missing. Mocking chunks.")
        yield b'mock_audio_data'
        return

    url = "https://api.deepgram.com/v1/speak?model=aura-asteria-en"
    
    headers = {
        "Authorization": f"Token {DEEPGRAM_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {"text": text}
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            async with client.stream("POST", url, headers=headers, json=payload) as resp:
                resp.raise_for_status()
                # Yield chunks as they arrive for sub-100ms TTFB
                async for chunk in resp.aiter_bytes(chunk_size=4096):
                    yield chunk
    except httpx.HTTPStatusError as e:
        logger.error(f"[TTS] Deepgram API Error: {e.response.text}")
    except Exception as e:
        logger.error(f"[TTS] Network Error: {e}")
