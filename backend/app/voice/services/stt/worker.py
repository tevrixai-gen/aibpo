import asyncio
import logging
import os
from app.voice.core.event_bus.redis_bus import EventBus

# Note: In a real production environment, we'd use faster-whisper.
# For now, we'll provide the structure and use an optional mock if libraries are missing.
try:
    from faster_whisper import WhisperModel
    HAS_WHISPER = True
except ImportError:
    HAS_WHISPER = False

logger = logging.getLogger(__name__)

class STTWorker:
    def __init__(self, model_size="small.en", device="cpu", compute_type="int8"):
        self.bus = EventBus(url=os.getenv("REDIS_URL", "redis://localhost:6379/0"))
        self.model = None
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type

    async def initialize(self):
        await self.bus.connect()
        if HAS_WHISPER:
            logger.info(f"📥 [STT] Loading Whisper model: {self.model_size} ({self.device})")
            self.model = WhisperModel(self.model_size, device=self.device, compute_type=self.compute_type)
        else:
            logger.warning("⚠️ [STT] faster-whisper not installed. Running in MOCK mode.")

    async def run(self):
        await self.initialize()
        logger.info("🎙️ [STT] Worker is listening for audio streams...")
        
        async for msg in self.bus.subscribe("audio_stream"):
            try:
                session_id = msg.get("session_id")
                audio_hex = msg.get("audio")
                if not audio_hex: continue
                
                audio_bytes = bytes.fromhex(audio_hex)
                
                if self.model:
                    # Rolling buffer logic would be implemented here for true streaming
                    segments, _ = self.model.transcribe(audio_bytes, beam_size=1)
                    for seg in segments:
                        if seg.text.strip():
                            await self.bus.publish("stt_text", {
                                "session_id": session_id,
                                "text": seg.text.strip()
                            })
                else:
                    # Mock transcription for testing
                    await asyncio.sleep(0.1)
                    await self.bus.publish("stt_text", {
                        "session_id": session_id,
                        "text": "Hello, this is a mock transcription."
                    })
            except Exception as e:
                logger.error(f"❌ [STT] Error processing audio: {e}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    worker = STTWorker()
    asyncio.run(worker.run())
