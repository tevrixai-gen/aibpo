import os
import httpx
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

DEEPGRAM_API_KEY = settings.DEEPGRAM_API_KEY

async def stt_stream(audio_chunk: bytes) -> str:
    """
    Speech-to-Text using Deepgram Nova-2.
    For ultra-low latency in production, this should be a persistent WebSocket,
    but for this iteration we use the high-performance REST endpoint.
    """
    if not audio_chunk:
        return ""
        
    if not DEEPGRAM_API_KEY:
        logger.warning("[STT] DEEPGRAM_API_KEY missing. Mocking response.")
        return "I need help with my account."

    url = "https://api.deepgram.com/v1/listen?model=nova-2&smart_format=true"
    
    headers = {
        "Authorization": f"Token {DEEPGRAM_API_KEY}",
        "Content-Type": "audio/x-mulaw" # Twilio stream default
    }
    
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.post(url, headers=headers, content=audio_chunk)
            resp.raise_for_status()
            data = resp.json()
            transcript = data.get("results", {}).get("channels", [{}])[0].get("alternatives", [{}])[0].get("transcript", "")
            return transcript
    except httpx.HTTPStatusError as e:
        logger.error(f"[STT] Deepgram API Error: {e.response.text}")
        return ""
    except Exception as e:
        logger.error(f"[STT] Network Error: {e}")
        return ""
