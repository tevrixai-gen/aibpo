import json
import websockets
import aiohttp
import asyncio
import logging
from core.config import settings

logger = logging.getLogger(__name__)

class SarvamClient:
    def __init__(self):
        self.api_key = settings.SARVAM_API_KEY
        self.stt_url = settings.SARVAM_STT_URL
        self.tts_url = settings.SARVAM_TTS_URL

    async def stream_stt(self, audio_generator, callback):
        """
        Streams audio to Sarvam Saaras v3 and calls back with partial/final transcripts.
        """
        headers = {"api-subscription-key": self.api_key}
        try:
            async with websockets.connect(self.stt_url, extra_headers=headers) as ws:
                # Initial handshake if required by Sarvam
                config = {
                    "config": {
                        "language_code": "hi-IN", # Default to Hindi
                        "model": "saaras_v3",
                        "audio_format": "wav", # or mulaw
                        "sampling_rate": 8000
                    }
                }
                await ws.send(json.dumps(config))

                async def send_audio():
                    async for chunk in audio_generator:
                        await ws.send(chunk)
                    # Send end of stream if necessary
                    await ws.send(json.dumps({"eof": True}))

                async def receive_transcripts():
                    async for message in ws:
                        data = json.loads(message)
                        if "transcript" in data:
                            await callback(data)

                await asyncio.gather(send_audio(), receive_transcripts())
        except Exception as e:
            logger.error(f"STT Streaming Error: {e}")

    async def fetch_tts_stream(self, text, language_code="hi-IN", voice="bulbul_v3"):
        """
        Calls Sarvam Bulbul v3 for word-by-word streaming audio.
        """
        payload = {
            "inputs": [text],
            "target_language_code": language_code,
            "speaker": voice,
            "model": "bulbul_v3",
            "sampling_rate": 8000,
            "enable_streaming": True
        }
        headers = {
            "api-subscription-key": self.api_key,
            "Content-Type": "application/json"
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(self.tts_url, json=payload, headers=headers) as response:
                if response.status == 200:
                    async for chunk in response.content.iter_any():
                        yield chunk
                else:
                    error_text = await response.text()
                    logger.error(f"TTS Streaming Error ({response.status}): {error_text}")

sarvam_client = SarvamClient()
