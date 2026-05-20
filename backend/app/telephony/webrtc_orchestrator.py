import asyncio
import logging
from typing import AsyncIterator

from app.ai.audio_emotion import predict_emotion
from app.ai.predict_next import predict_next, prefetch_context
from app.services.semantic_cache import get_semantic_cache
from app.telephony.voice_humanizer import VoiceHumanizer
from app.streaming.elevenlabs_tts import elevenlabs_stream, get_voice_settings
from app.telephony.predictive_engine import PredictiveEngine

logger = logging.getLogger(__name__)

def user_is_speaking(ws) -> bool:
    # Check if user is speaking to handle barge-in interrupt
    return getattr(ws, "is_speaking", False)

def stop_tts(ws):
    logger.info("Stopping TTS due to barge-in")
    setattr(ws, "interrupt", True)

async def mock_llm_stream(partial: str, ctx: str, history: list) -> AsyncIterator[str]:
    # Mock LLM streaming
    yield "I understand your concern. "
    yield "Let me check that for you."

async def handle_stream(ws, voice_id: str, company_id: str):
    """
    Full Duplex WebRTC Orchestrator.
    Handles Edge STT partials, audio emotion, prefetch, semantic cache, and streaming TTS.
    """
    history = []

    async for msg in ws:  # msg expected to be dict with audio/partial_text
        audio = msg.get("audio", b"")
        partial = msg.get("partial_text")

        # 1. Parallel: Audio Emotion Model
        emotion_task = asyncio.create_task(predict_emotion(audio))

        # 2. Early start on partial STT
        if partial and len(partial.split()) > 4:
            # Predict Intent + Next-Sentence Pre-fetch
            intent, _ = PredictiveEngine.evaluate_interim(partial)
            topics = predict_next(intent, partial)
            prefetch_f = asyncio.create_task(prefetch_context(company_id, topics))

            # Semantic Cache Check
            cached = await get_semantic_cache(company_id, partial)
            emotion = await emotion_task

            if cached:
                # Instant hit path
                humanized = VoiceHumanizer.add_filler(cached, emotion, turn=len(history)+1)
                settings = get_voice_settings(emotion)
                async for audio_out in elevenlabs_stream(humanized, voice_id, settings):
                    await ws.send_bytes(audio_out)
                continue

            ctx = await prefetch_f
            text_stream = mock_llm_stream(partial, ctx, history)

            # 3. Stream TTS while LLM is generating
            async for chunk in text_stream:
                humanized = VoiceHumanizer.add_filler(chunk, emotion, turn=len(history)+1)
                settings = get_voice_settings(emotion)
                async for audio_out in elevenlabs_stream(humanized, voice_id, settings):
                    # Barge-in check (Interruptible)
                    if user_is_speaking(ws):
                        stop_tts(ws)
                        break
                    await ws.send_bytes(audio_out)

                if getattr(ws, "interrupt", False):
                    setattr(ws, "interrupt", False)
                    break

            history.append({"user": partial})
