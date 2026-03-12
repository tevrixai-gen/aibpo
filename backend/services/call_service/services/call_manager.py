import asyncio
import logging
from infrastructure.websocket.ws_manager import ws_manager
from services.stt_service.sarvam_client import sarvam_client
from services.intent_service.intent_router import intent_router
from services.sentiment_service.sentiment_engine import sentiment_engine
from services.call_service.services.call_state_machine import call_fsm
from services.call_service.services.escalation_service import escalation_service
from services.llm_service.gemini_client import gemini_client
from services.llm_service.knowledge_service import knowledge_service
from core.config import settings
from services.tts_service.phrase_cache import phrase_cache
from infrastructure.kafka.kafka_client import kafka_client

logger = logging.getLogger(__name__)

class CallOrchestrator:
    def __init__(self, call_id: str, customer_profile: dict = None):
        self.call_id = call_id
        self.customer_profile = customer_profile or {}
        self.current_state = "GREETING"
        self.audio_queue = asyncio.Queue()
        self.last_sentiment = 0.0
        self.negative_turns = 0
        self.is_active = True
        self.language = self.customer_profile.get("language", "hi-IN")
        self.full_transcript = []

    async def start_call_pipeline(self):
        """
        Launches the parallel streams for STT, Sentiment, and Response generation.
        """
        logger.info(f"Starting pipeline for call: {self.call_id}")
        
        # Initial Greeting (FSM Path - Layer 6)
        greeting = call_fsm.get_response_for_state("GREETING")
        await self._play_audio_response(greeting)

        # 1. Start STT Stream (Parallel Task)
        stt_task = asyncio.create_task(
            sarvam_client.stream_stt(self._audio_generator(), self._handle_transcript)
        )
        
        # 2. Start Sentiment Analysis (Async)
        # In a real system, we'd pipe the same audio stream to the sentiment engine
        
        await stt_task
        self.is_active = False
        logger.info(f"Pipeline ended for call: {self.call_id}")
        
        # 3. Send Call Completed Event to Kafka
        await kafka_client.send_event("call_events", {
            "type": "call_completed",
            "call_id": self.call_id,
            "customer_id": self.customer_profile.get("customer_id"),
            "transcript": " ".join(self.full_transcript),
            "timestamp": "now" # In real app, use datetime
        })

    async def _audio_generator(self):
        while self.is_active:
            chunk = await self.audio_queue.get()
            if chunk is None:
                break
            yield chunk

    async def _handle_transcript(self, data: dict):
        transcript = data.get("transcript", "")
        is_final = data.get("is_final", False)
        
        if is_final:
            self.full_transcript.append(transcript)
        
        if self._should_trigger_response(transcript, is_final):
            # 1. Classify Intent (Local Layer 8)
            result = await intent_router.classify_intent(transcript)
            intent = result["intent"]
            
            # 2. Analyze Sentiment (Layer 3B)
            # In a full impl, this would use audio. Here we mock from transcript style.
            self.last_sentiment = -0.8 if "angry" in transcript.lower() else 0.0
            
            # 3. Check for Escalation (Layer 3)
            if self.last_sentiment < -0.5:
                self.negative_turns += 1
            if escalation_service.should_escalate(self.last_sentiment, self.negative_turns):
                await self._handle_escalation()
                return

            # 4. Determine Path: FSM vs LLM
            next_state = call_fsm.get_next_state(self.current_state, intent)
            
            if next_state == "LLM_FALLBACK":
                await self._generate_llm_response(transcript)
            else:
                self.current_state = next_state
                response_text = call_fsm.get_response_for_state(next_state)
                await self._play_audio_response(response_text)

    def _should_trigger_response(self, transcript: str, is_final: bool) -> bool:
        if is_final: return True
        # Speculative Triggering logic (Layer 5)
        trigger_keywords = ["emi", "payment", "help", "thank you", "kya"]
        return any(kw in transcript.lower() for kw in trigger_keywords) and len(transcript.split()) > 2

    async def _handle_escalation(self):
        msg = escalation_service.get_escalation_message(self.language)
        await self._play_audio_response(msg)
        # Signal telecom gateway to transfer call
        await ws_manager.broadcast_to_call(self.call_id, {"action": "transfer", "to": "human_agent"})
        self.is_active = False

    async def _generate_llm_response(self, user_input: str):
        """Tier 3: LLM Path with prompt caching and RAG context."""
        
        # 1. Fetch relevant knowledge (RAG)
        context = await knowledge_service.query_knowledge(user_input)
        
        # 2. Build BPO Persona Prompt
        system_prompt = f"{settings.BPO_PERSONA_PROMPT}\n\n"
        if context:
            system_prompt += f"Relevant Loan Information:\n{context}\n\n"
        
        system_prompt += f"Customer Mood: {self.last_sentiment}. Current Call ID: {self.call_id}."
        
        messages = [{"role": "user", "content": user_input}]
        
        # Adjust LLM tone based on sentiment behavior (Layer 13)
        adj = sentiment_engine.get_behavior_adjustment(self.last_sentiment)
        logger.info(f"Adjusting AI persona: {adj}")

        async for token in gemini_client.get_streaming_response(system_prompt, messages):
            # Parallel Pipeline (Layer 12): Pipe LLM tokens to TTS immediately
            async for audio_chunk in sarvam_client.fetch_tts_stream(token, self.language):
                await ws_manager.stream_audio_chunk(self.call_id, audio_chunk)

    async def _play_audio_response(self, text: str):
        """Helper to stream full text via TTS. Checks phrase cache first (Layer 11)."""
        # 1. Check Phrase Cache for pre-recorded WAV (<10ms)
        cache_found = False
        async for chunk in phrase_cache.get_audio_stream(text):
            await ws_manager.stream_audio_chunk(self.call_id, chunk)
            cache_found = True
        
        if cache_found:
            return

        # 2. Fallback to Sarvam Dual-Stream TTS
        async for audio_chunk in sarvam_client.fetch_tts_stream(text, self.language):
            await ws_manager.stream_audio_chunk(self.call_id, audio_chunk)

    async def receive_audio_chunk(self, chunk: bytes):
        await self.audio_queue.put(chunk)

call_registry: dict[str, CallOrchestrator] = {}
