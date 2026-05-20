import asyncio
import logging
import os
from app.voice.core.event_bus.redis_bus import EventBus

try:
    from transformers import pipeline
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False

logger = logging.getLogger(__name__)

class NLPWorker:
    def __init__(self):
        self.bus = EventBus(url=os.getenv("REDIS_URL", "redis://localhost:6379/0"))
        self.intent_model = None

    async def initialize(self):
        await self.bus.connect()
        if HAS_TRANSFORMERS:
            logger.info("🧠 [NLP] Loading DistilBERT intent model...")
            # Using a generic sentiment analysis as placeholder for intent classification
            self.intent_model = pipeline("text-classification", model="distilbert-base-uncased-finetuned-sst-2-english")
        else:
            logger.warning("⚠️ [NLP] transformers not installed. Running in MOCK mode.")

    async def run(self):
        await self.initialize()
        logger.info("🧠 [NLP] Worker is listening for NLP requests...")
        
        async for msg in self.bus.subscribe("nlp_request"):
            try:
                session_id = msg.get("session_id")
                text = msg.get("text")
                if not text: continue

                if self.intent_model:
                    result = self.intent_model(text)[0]
                    intent = result["label"]
                    confidence = result["score"]
                else:
                    intent = "GENERIC_INQUIRY"
                    confidence = 0.9

                await self.bus.publish("nlp_result", {
                    "session_id": session_id,
                    "intent": intent,
                    "confidence": confidence,
                    "text": text
                })
                logger.info(f"🎯 [NLP] Detected intent: {intent} for session {session_id}")
            except Exception as e:
                logger.error(f"❌ [NLP] Error processing text: {e}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    worker = NLPWorker()
    asyncio.run(worker.run())
