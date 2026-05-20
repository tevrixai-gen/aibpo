import httpx
import os

API_KEY = os.getenv("ELEVENLABS_API_KEY", "")

async def create_voice(name: str, audio_samples: list[bytes]):
    files = [("files", ("sample.wav", s, "audio/wav")) for s in audio_samples]
    data = {"name": name, "description": "brand voice"}
    headers = {"xi-api-key": API_KEY}

    async with httpx.AsyncClient(timeout=30) as c:
        r = await c.post(
            "https://api.elevenlabs.io/v1/voices/add",
            headers=headers,
            data=data,
            files=files
        )
    return r.json().get("voice_id")
