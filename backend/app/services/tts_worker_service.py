from app.workers.tts_worker import TTSWorker

class TTSWorkerService:

    @staticmethod
    async def synthesize_speech(text, voice_id=None):
        return await TTSWorker.process(text, voice_id)

import httpx

async def synthesize_audio(text):

    async with httpx.AsyncClient() as client:
        res = await client.post(
            "https://api.elevenlabs.io/v1/text-to-speech",
            json={"text": text},
            headers={"xi-api-key": "YOUR_KEY"}
        )

    return res.content