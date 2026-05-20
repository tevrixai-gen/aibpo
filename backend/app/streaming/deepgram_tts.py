"""
app/streaming/deepgram_tts.py
==============================
Production Deepgram TTS — Streaming Synthesis

Deepgram Aura: lowest latency TTS available commercially.
TTFB (time-to-first-byte audio): ~80-120ms.
Streams chunk-by-chunk — caller hears first word before full sentence rendered.
"""

import logging
import time
from typing import AsyncIterator, Optional

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)

DEEPGRAM_TTS_URL = "https://api.deepgram.com/v1/speak"

# Voice model options:
#   aura-asteria-en  — female, clear (default)
#   aura-orion-en    — male, professional
#   aura-luna-en     — female, warm
TTS_MODEL    = "aura-asteria-en"
AUDIO_FORMAT = "mulaw"          # 8kHz mulaw — matches phone/Exotel codec
CHUNK_SIZE   = 4096             # 4KB chunks = ~250ms of audio at 8kHz mulaw


class DeepgramTTSStream:
    """
    Deepgram TTS streaming client.
    Yields PCM/mulaw audio chunks as they arrive from the API.
    """

    def __init__(self):
        self._api_key = settings.DEEPGRAM_API_KEY or ""
        self._client: Optional[httpx.AsyncClient] = None
        self.voice = TTS_MODEL  # Default voice

    def set_voice(self, voice_id: str):
        self.voice = voice_id

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(connect=2.0, read=10.0, write=2.0, pool=10.0),
                limits=httpx.Limits(max_connections=50, max_keepalive_connections=20),
            )
        return self._client

    async def synthesize_stream(self, text: str) -> AsyncIterator[bytes]:
        """
        Stream TTS audio for given text.
        Yields bytes chunks as they arrive — first chunk in ~100ms.
        """
        if not text or not text.strip():
            return

        if not self._api_key:
            logger.warning("[TTS] No DEEPGRAM_API_KEY — yielding mock audio")
            yield b"\x00" * 160  # 20ms of silence
            return

        # Only use Deepgram native models for this implementation
        active_voice = self.voice if self.voice.startswith("aura-") else TTS_MODEL
        url = f"{DEEPGRAM_TTS_URL}?model={active_voice}&encoding={AUDIO_FORMAT}&sample_rate=8000"
        headers = {
            "Authorization": f"Token {self._api_key}",
            "Content-Type": "application/json",
        }
        payload = {"text": text}

        start = time.monotonic()
        first_chunk = True
        try:
            client = await self._get_client()
            async with client.stream("POST", url, headers=headers, json=payload) as resp:
                resp.raise_for_status()
                async for chunk in resp.aiter_bytes(chunk_size=CHUNK_SIZE):
                    if chunk:
                        if first_chunk:
                            ttfb_ms = (time.monotonic() - start) * 1000
                            logger.info(f"[TTS] TTFB={ttfb_ms:.0f}ms text='{text[:40]}'")
                            first_chunk = False
                        yield chunk
        except httpx.HTTPStatusError as e:
            logger.error(f"[TTS] HTTP {e.response.status_code}: {e.response.text[:200]}")
        except httpx.TimeoutException:
            logger.warning("[TTS] Timeout on synthesis")
        except Exception as e:
            logger.error(f"[TTS] Error: {e}")

    async def close(self):
        if self._client and not self._client.is_closed:
            await self._client.aclose()
