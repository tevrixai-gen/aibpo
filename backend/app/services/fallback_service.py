import logging

logger = logging.getLogger(__name__)

class FallbackService:
    @staticmethod
    async def fallback_llm(prompt: str) -> str:
        logger.warning("LLM Fallback Triggered: Using fast local model or predefined script.")
        # E.g., Use Phi-3-mini locally or a standard script
        return "I am having trouble connecting to my brain, please hold on or let me transfer you."

    @staticmethod
    async def fallback_tts(text: str) -> bytes:
        logger.warning("TTS Fallback Triggered: Using basic system voice.")
        # E.g., basic offline pyttsx3 or basic pre-recorded audio
        return b"fallback_audio_bytes"

async def safe_llm(prompt: str, primary_func):
    try:
        # Wrap the primary function
        return await primary_func(prompt)
    except Exception as e:
        logger.error(f"Primary LLM failed: {e}")
        return await FallbackService.fallback_llm(prompt)
