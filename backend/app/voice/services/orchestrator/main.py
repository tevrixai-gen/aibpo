import asyncio
import logging
import os
from app.voice.core.event_bus.redis_bus import EventBus
from app.voice.core.session.session_manager import CallSession
from app.voice.core.interrupt.interrupt_handler import InterruptHandler

logger = logging.getLogger(__name__)

class Orchestrator:
    def __init__(self):
        self.bus = EventBus(url=os.getenv("REDIS_URL", "redis://localhost:6379/0"))
        self.sessions = {}
        self.interruptor = InterruptHandler()

    async def initialize(self):
        await self.bus.connect()
        logger.info("🧠 [Orchestrator] Initialized and connected to Event Bus.")

    async def run(self):
        await self.initialize()
        
        # Subscribe to transcription updates
        async for msg in self.bus.subscribe("stt_text"):
            try:
                session_id = msg.get("session_id")
                text = msg.get("text")
                if not session_id or not text: continue

                # Get or create session
                if session_id not in self.sessions:
                    self.sessions[session_id] = CallSession(session_id)
                
                session = self.sessions[session_id]
                session.update_text(text)
                logger.info(f"📝 [Orchestrator] Session {session_id} | Text: {text}")

                # 1. Interrupt Detection (Barge-in)
                if self.interruptor.detect_interrupt(text):
                    self.interruptor.handle(session)
                    # Notify TTS and Gateway to stop playback
                    await self.bus.publish("stop_playback", {"session_id": session_id})
                    # Re-trigger LLM if needed or just wait for more context
                    continue

                # 2. Early Intent Prediction (Trigger at 2+ words)
                if len(session.partial_text.split()) >= 2 and not session.intent:
                    logger.info(f"⚡ [Orchestrator] Triggering early NLP for {session_id}")
                    await self.bus.publish("nlp_request", {
                        "session_id": session_id,
                        "text": session.partial_text
                    })

                # 3. LLM Pre-emptive Generation
                # In a real system, we might wait for the NLP result to arrive on another channel
                # But here we'll assume the LLM worker might start once we have enough context
                if len(session.partial_text.split()) >= 3 and not session.llm_active:
                    session.llm_active = True
                    logger.info(f"🔥 [Orchestrator] Triggering pre-emptive LLM for {session_id}")
                    await self.bus.publish("llm_request", {
                        "session_id": session_id,
                        "text": session.partial_text
                    })

            except Exception as e:
                logger.error(f"❌ [Orchestrator] Error processing message: {e}")

    async def handle_nlp_results(self):
        """Separate task to handle NLP results and update session intent."""
        async for msg in self.bus.subscribe("nlp_result"):
            session_id = msg.get("session_id")
            intent = msg.get("intent")
            if session_id in self.sessions:
                self.sessions[session_id].intent = intent
                logger.info(f"🎯 [Orchestrator] Intent confirmed for {session_id}: {intent}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    orch = Orchestrator()
    
    loop = asyncio.get_event_loop()
    # Run both the main loop and NLP result handler
    loop.create_task(orch.handle_nlp_results())
    loop.run_until_complete(orch.run())
