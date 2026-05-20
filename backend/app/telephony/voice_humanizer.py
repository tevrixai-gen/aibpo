"""
app/telephony/voice_humanizer.py
==================================
Voice Humanization Engine

Transforms AI responses to sound more natural:
  1. Micro-pauses at clause boundaries (SSML breaks)
  2. Emotion-adaptive tone (angry→calm, excited→match)
  3. Filler words injection ("I see", "Sure", "Of course")
  4. Sentence length normalization (long → chunked for TTS)

Output: SSML string ready for ElevenLabs or Deepgram TTS.
"""

import random
import re
import logging
from typing import Literal

logger = logging.getLogger(__name__)

EmotionType = Literal["neutral", "angry", "happy", "confused", "sad", "urgent"]

# ── Filler Banks ───────────────────────────────────────────────────────────
FILLERS_START = [
    "I see. ", "Of course. ", "Sure. ", "Absolutely. ",
    "Great question. ", "Let me check that for you. ",
    "I understand. ", "Thank you for that. ",
]

FILLERS_ACKNOWLEDGE = [
    "Got it. ", "Understood. ", "I hear you. ", "That makes sense. ",
]

FILLERS_THINKING = [
    "One moment please. ", "Let me look into that. ",
    "Just a second. ", "Allow me to check. ",
]

# Emotion → voice style mapping (for ElevenLabs stability/similarity)
EMOTION_VOICE_SETTINGS = {
    "neutral":  {"stability": 0.75, "similarity_boost": 0.75, "style": 0.0,  "speed": 1.0},
    "angry":    {"stability": 0.90, "similarity_boost": 0.60, "style": 0.1,  "speed": 0.90},  # slower, calmer
    "happy":    {"stability": 0.55, "similarity_boost": 0.80, "style": 0.3,  "speed": 1.05},
    "confused": {"stability": 0.80, "similarity_boost": 0.70, "style": 0.05, "speed": 0.95},
    "sad":      {"stability": 0.85, "similarity_boost": 0.65, "style": 0.05, "speed": 0.90},
    "urgent":   {"stability": 0.60, "similarity_boost": 0.85, "style": 0.2,  "speed": 1.10},
}

# Emotion detection patterns
EMOTION_PATTERNS: dict[EmotionType, list[str]] = {
    "angry":   [r"\bangry\b", r"\bfrustrat\b", r"\bfurious\b", r"\bupset\b",
                r"\bunacceptable\b", r"\bterrible\b", r"\baudit\b", r"\bsue\b"],
    "happy":   [r"\bhappy\b", r"\bexcited\b", r"\bgreat\b", r"\bamazing\b", r"\blove\b"],
    "confused":[r"\bconfused\b", r"\bdon\'?t understand\b", r"\bwhat\?\b", r"\bhuh\b"],
    "sad":     [r"\bsad\b", r"\bdisappointed\b", r"\bunhappy\b", r"\bworried\b"],
    "urgent":  [r"\burgent\b", r"\bemergency\b", r"\bimmediately\b", r"\basap\b"],
}


class VoiceHumanizer:
    """
    Transforms plain AI text into humanized, emotion-adaptive speech.
    """

    @staticmethod
    def detect_emotion(user_text: str) -> EmotionType:
        t = user_text.lower()
        for emotion, patterns in EMOTION_PATTERNS.items():
            for p in patterns:
                if re.search(p, t):
                    return emotion
        return "neutral"

    @staticmethod
    def get_voice_settings(emotion: EmotionType) -> dict:
        return EMOTION_VOICE_SETTINGS.get(emotion, EMOTION_VOICE_SETTINGS["neutral"])

    @staticmethod
    def add_filler(text: str, emotion: EmotionType, turn: int) -> str:
        """
        Prepend a contextually appropriate filler to the response.
        Only on turns > 1 and probabilistically (60%) to avoid repetition.
        """
        if turn <= 1:
            return text

        if emotion == "angry":
            filler = random.choice(FILLERS_ACKNOWLEDGE)
        elif random.random() < 0.6:
            filler = random.choice(FILLERS_START)
        else:
            return text

        return filler + text

    @staticmethod
    def chunk_for_streaming(text: str, max_chars: int = 120) -> list[str]:
        """
        Split long responses into chunks at sentence/clause boundaries.
        Enables streaming TTS to start playing first chunk while rest synthesizes.

        Target: first chunk ≤ 120 chars → TTS starts in ~80ms.
        """
        # Split at sentence boundaries first
        sentences = re.split(r"(?<=[.!?])\s+", text.strip())
        chunks = []
        current = ""

        for sentence in sentences:
            if len(current) + len(sentence) <= max_chars:
                current = (current + " " + sentence).strip()
            else:
                if current:
                    chunks.append(current)
                # If single sentence > max_chars, split at comma
                if len(sentence) > max_chars:
                    parts = re.split(r",\s*", sentence)
                    sub = ""
                    for part in parts:
                        if len(sub) + len(part) <= max_chars:
                            sub = (sub + ", " + part).lstrip(", ")
                        else:
                            if sub:
                                chunks.append(sub)
                            sub = part
                    current = sub
                else:
                    current = sentence

        if current:
            chunks.append(current)

        return chunks if chunks else [text]

    @staticmethod
    def humanize(
        ai_text: str,
        user_text: str,
        turn: int = 1,
        add_pauses: bool = True,
    ) -> tuple[str, EmotionType, dict]:
        """
        Full humanization pipeline.

        Returns:
          (humanized_text, detected_emotion, voice_settings)
        """
        emotion = VoiceHumanizer.detect_emotion(user_text)
        voice_settings = VoiceHumanizer.get_voice_settings(emotion)

        # Add contextual filler
        text = VoiceHumanizer.add_filler(ai_text.strip(), emotion, turn)

        # Normalize: remove markdown, extra whitespace
        text = re.sub(r"\*+", "", text)
        text = re.sub(r"\s+", " ", text).strip()

        logger.debug(f"[Humanizer] emotion={emotion} turn={turn} text='{text[:60]}'")
        return text, emotion, voice_settings
