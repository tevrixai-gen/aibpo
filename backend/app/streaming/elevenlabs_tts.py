import os
import httpx
import logging
from typing import AsyncIterator

logger = logging.getLogger(__name__)
API_KEY = os.getenv("ELEVENLABS_API_KEY", "")

def get_voice_settings(emotion: str):
    return {
        "angry":    {"stability": 0.3, "similarity_boost": 0.6, "style": 0.7},
        "happy":    {"stability": 0.8, "similarity_boost": 0.9, "style": 0.9},
        "confused": {"stability": 0.5, "similarity_boost": 0.7, "style": 0.6},
        "neutral":  {"stability": 0.7, "similarity_boost": 0.8, "style": 0.7},
    }.get(emotion, {"stability": 0.7, "similarity_boost": 0.8, "style": 0.7})

async def elevenlabs_stream(text: str, voice_id: str, settings: dict) -> AsyncIterator[bytes]:
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/stream"
    headers = {
        "Accept": "audio/mpeg",
        "xi-api-key": API_KEY,
        "Content-Type": "application/json"
    }
    payload = {
        "text": text,
        "model_id": "eleven_monolingual_v1",
        "voice_settings": settings
    }
    async with httpx.AsyncClient() as client:
        async with client.stream("POST", url, json=payload, headers=headers) as response:
            async for chunk in response.aiter_bytes():
                if chunk:
                    yield chunk

async def tts_stream(text_stream: AsyncIterator[str], voice_id: str, emotion: str) -> AsyncIterator[bytes]:
    settings = get_voice_settings(emotion)
    async for chunk_text in text_stream:
        async for audio_chunk in elevenlabs_stream(chunk_text, voice_id, settings):
            yield audio_chunk
