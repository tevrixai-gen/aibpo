# app/voice/vad.py

import torch
import numpy as np
import logging

logger = logging.getLogger(__name__)

class VADService:
    """
    High-Performance Voice Activity Detection.
    Uses Silero VAD for frame-level (<20ms) accuracy.
    Runs on CPU to preserve GPU for STT/LLM.
    """

    def __init__(self, threshold: float = 0.5):
        self.model, utils = torch.hub.load(
            repo_or_dir='snakers4/silero-vad',
            model='silero_vad',
            force_reload=False,
            onnx=True
        )
        self.threshold = threshold
        self.reset_states()

    def reset_states(self):
        self.model.reset_states()

    def is_speech(self, audio_bytes: bytes, sample_rate: int = 16000) -> bool:
        """
        Processes an audio chunk and returns True if speech is detected.
        Expects 16-bit PCM mono audio.
        """
        try:
            # Convert bytes to float32 tensor
            audio_int16 = np.frombuffer(audio_bytes, dtype=np.int16)
            audio_float32 = audio_int16.astype(np.float32) / 32768.0
            
            # Silero expects (batch_size, samples)
            tensor = torch.from_numpy(audio_float32).unsqueeze(0)
            
            # Get speech probability
            speech_prob = self.model(tensor, sample_rate).item()
            
            return speech_prob > self.threshold
        except Exception as e:
            logger.error(f"VAD Error: {e}")
            return False
