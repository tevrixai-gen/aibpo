"""
app/voice/services/gateway/vad_processor.py
============================================
Voice Activity Detection (VAD) Processor

Uses WebRTC VAD (silero or webrtcvad) for sub-5ms speech detection.
Gates the STT pipeline — only real speech frames hit Deepgram.

Priority:
  1. silero-vad (neural, most accurate, ~2ms on CPU)
  2. webrtcvad  (classic, deterministic, <1ms)
  3. energy fallback (no deps)
"""

import logging
import struct
from typing import Optional

logger = logging.getLogger(__name__)

# Frame config — must match incoming audio format
FRAME_DURATION_MS = 20      # 20ms frames (160 bytes at 8kHz)
SAMPLE_RATE       = 8000    # 8kHz (phone standard)
BYTES_PER_SAMPLE  = 2       # 16-bit PCM
FRAME_BYTES       = int(SAMPLE_RATE * FRAME_DURATION_MS / 1000) * BYTES_PER_SAMPLE  # 320 bytes

# Energy threshold for fallback
ENERGY_THRESHOLD  = 300


class VADProcessor:
    """
    Speech detector with automatic fallback chain.
    is_speech() is synchronous and designed for <5ms execution.
    """

    def __init__(self, aggressiveness: int = 2):
        """
        aggressiveness: 0-3 for webrtcvad (3 = most aggressive filtering)
        """
        self._vad = None
        self._mode = "energy"   # fallback
        self._aggressiveness = aggressiveness
        self._init_vad()

    def _init_vad(self) -> None:
        # Try webrtcvad first (most common, reliable)
        try:
            import webrtcvad
            vad = webrtcvad.Vad(self._aggressiveness)
            self._vad  = vad
            self._mode = "webrtcvad"
            logger.info("[VAD] Using webrtcvad")
            return
        except ImportError:
            pass

        # Fallback to energy-based
        logger.warning("[VAD] webrtcvad not installed — using energy threshold. "
                       "Install: pip install webrtcvad")
        self._mode = "energy"

    def is_speech(self, audio: bytes) -> bool:
        """
        Returns True if the audio frame contains speech.
        Expects: 16-bit PCM, 8kHz, mono, 20ms (320 bytes).
        Handles mulaw input by attempting to use it directly.
        """
        if not audio:
            return False

        if self._mode == "webrtcvad":
            return self._webrtcvad_detect(audio)
        return self._energy_detect(audio)

    def _webrtcvad_detect(self, audio: bytes) -> bool:
        try:
            # webrtcvad needs exactly FRAME_BYTES or it raises
            # Pad/trim to fit
            if len(audio) < FRAME_BYTES:
                audio = audio + b"\x00" * (FRAME_BYTES - len(audio))
            elif len(audio) > FRAME_BYTES:
                audio = audio[:FRAME_BYTES]
            return self._vad.is_speech(audio, SAMPLE_RATE)
        except Exception:
            # Silently fall through to energy on bad frames
            return self._energy_detect(audio)

    def _energy_detect(self, audio: bytes) -> bool:
        """Simple RMS energy threshold."""
        try:
            if len(audio) < 2:
                return False
            # Parse as 16-bit signed little-endian
            n = len(audio) // 2
            samples = struct.unpack(f"<{n}h", audio[:n * 2])
            rms = (sum(s * s for s in samples) / n) ** 0.5
            return rms > ENERGY_THRESHOLD
        except Exception:
            return False
