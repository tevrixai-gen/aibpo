from app.workers.stt_worker import STTWorker

class STTWorkerService:

    @staticmethod
    async def transcribe_audio(audio_url):
        return await STTWorker.process(audio_url)

import httpx

async def transcribe_stream(audio_chunk):

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.deepgram.com/v1/listen",
            headers={"Authorization": "Token YOUR_KEY"},
            content=audio_chunk
        )

    return response.json().get("results", {}).get("channels", [{}])[0].get("alternatives", [{}])[0].get("transcript", "")