# app/workers/tts_worker.py

class TTSWorker:

    async def generate_audio(self, text: str):
        return {
            "audio_url": "https://cdn.company.com/generated-audio.mp3"
        }