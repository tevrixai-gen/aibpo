import aiohttp
import logging
from core.config import settings
from typing import List, Dict

logger = logging.getLogger(__name__)

class SarvamTranslate:
    """
    Sarvam Translate API wrapper for Hi/Te ↔ En.
    Reduces LLM token costs by translating to English for reasoning and back to local language for TTS.
    """
    def __init__(self):
        self.api_key = settings.SARVAM_API_KEY
        self.url = "https://api.sarvam.ai/translate"

    async def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        """
        Translates a single string.
        """
        payload = {
            "input": text,
            "source_language_code": source_lang,
            "target_language_code": target_lang,
            "speaker_gender": "Female"
        }
        headers = {
            "api-subscription-key": self.api_key,
            "Content-Type": "application/json"
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(self.url, json=payload, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("translated_text", text)
                else:
                    error_text = await response.text()
                    logger.error(f"Translation Error ({response.status}): {error_text}")
                    return text

    async def batch_translate(self, texts: List[str], source_lang: str, target_lang: str) -> List[str]:
        """
        Batched translation for efficiency.
        """
        # Sarvam might have a batch endpoint or we handle it via gather
        import asyncio
        tasks = [self.translate(t, source_lang, target_lang) for t in texts]
        return await asyncio.gather(*tasks)

sarvam_translate = SarvamTranslate()
