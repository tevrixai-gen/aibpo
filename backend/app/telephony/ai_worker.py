"""
app/telephony/ai_worker.py
===========================
FAANG-Level Streaming AI Worker

This worker joins a LiveKit room as a participant, subscribes to the caller's
audio track, and runs the full duplex pipeline:

  LiveKit Audio Track
      ↓ (PCM chunks, real-time)
  VAD  →  buffer accumulation
      ↓ (utterance complete)
  Deepgram STT  (persistent WebSocket, <200ms)
      ↓ (transcript)
  Intent Detection  (DistilBERT or regex, <20ms)
      ↓
  LLM Streaming  (GPT-4o / Groq, token streaming)
      ↓ (token by token)
  TTS Streaming  (Deepgram Aura, chunk-by-chunk)
      ↓
  LiveKit Audio Track (publish back to room)

Barge-in: if VAD detects new speech while AI is speaking → interrupt immediately.

Performance targets:
  - STT latency:       <300ms (Deepgram Nova-2 streaming)
  - LLM TTFT:          <500ms (gpt-4o-mini streaming)
  - TTS TTFB:          <100ms (Deepgram Aura streaming)
  - Total E2E latency: <900ms (well under 1s human threshold)
"""

import asyncio
import json
import logging
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import AsyncIterator, Optional

from app.core.config import settings
from app.streaming.deepgram_stt import DeepgramSTTStream
from app.streaming.openai_llm import OpenAIStreamingLLM
from app.streaming.deepgram_tts import DeepgramTTSStream
from app.voice.vad import VADProcessor
from app.services.memory_engine import MemoryEngine
from app.services.response_engine import generate_response
from app.core.redis import redis_client

logger = logging.getLogger(__name__)


class WorkerState(Enum):
    IDLE        = "idle"
    LISTENING   = "listening"
    PROCESSING  = "processing"
    SPEAKING    = "speaking"
    INTERRUPTED = "interrupted"


@dataclass
class CallContext:
    call_id: str
    company_id: str
    did: str
    caller: str
    company_config: dict = field(default_factory=dict)
    turn_count: int = 0
    total_latency_ms: float = 0.0


class AIWorker:
    """
    Core AI Worker — runs inside a LiveKit room participant.
    Designed for: high concurrency, barge-in, <1s E2E latency.
    """

    def __init__(self, call_id: str, meta: dict):
        self.call_id      = call_id
        self.meta         = meta
        self.state        = WorkerState.IDLE
        self._active      = True
        self._interrupt   = asyncio.Event()

        # Pipeline components
        self.vad          = VADProcessor()
        self.stt          = DeepgramSTTStream(call_id)
        self.llm          = OpenAIStreamingLLM()
        self.tts          = DeepgramTTSStream()

        # Call context loaded from Redis
        self.ctx: Optional[CallContext] = None

        # Audio output queue — TTS chunks are queued here for ordered playback
        self._audio_out_q: asyncio.Queue = asyncio.Queue(maxsize=256)

    # ── Lifecycle ──────────────────────────────────────────────────────────

    async def start(self, audio_stream: AsyncIterator[bytes]) -> None:
        """
        Entry point. Runs concurrent tasks:
          1. Audio ingress + VAD + STT
          2. Audio egress (TTS → room)
          3. Control (timeout, keepalive)
        """
        logger.info(f"[AIWorker] Starting for call_id={self.call_id}")
        self.ctx = await self._load_context()

        tasks = [
            asyncio.create_task(self._ingress_loop(audio_stream), name=f"ingress-{self.call_id}"),
            asyncio.create_task(self._egress_loop(),              name=f"egress-{self.call_id}"),
            asyncio.create_task(self._keepalive_loop(),           name=f"keepalive-{self.call_id}"),
        ]
        try:
            # Say greeting immediately (non-blocking)
            asyncio.create_task(self._speak_greeting())
            await asyncio.gather(*tasks)
        except asyncio.CancelledError:
            pass
        finally:
            self._active = False
            for t in tasks:
                t.cancel()
            await self._cleanup()
            logger.info(f"[AIWorker] Stopped | call_id={self.call_id} | turns={self.ctx.turn_count}")

    def stop(self):
        self._active = False

    # ── Ingress: Audio → VAD → STT → LLM → TTS ────────────────────────────

    async def _ingress_loop(self, audio_stream: AsyncIterator[bytes]) -> None:
        """
        Processes incoming PCM audio frames.
        VAD gates the STT: only speech frames go to Deepgram.
        Barge-in: new speech while AI is speaking triggers interrupt.
        """
        utterance_buffer: list[bytes] = []
        speech_started = False
        silence_frames = 0
        SILENCE_THRESHOLD = 15   # ~300ms of silence at 20ms frames

        async for frame in audio_stream:
            if not self._active:
                break

            is_speech = self.vad.is_speech(frame)

            # ── Barge-in detection ──
            if is_speech and self.state == WorkerState.SPEAKING:
                logger.info(f"[AIWorker] BARGE-IN detected — interrupting TTS")
                await self._trigger_interrupt()
                utterance_buffer.clear()
                speech_started = False
                silence_frames = 0
                self.state = WorkerState.LISTENING
                continue

            # ── Utterance accumulation ──
            if is_speech:
                if not speech_started:
                    speech_started = True
                    self.state = WorkerState.LISTENING
                utterance_buffer.append(frame)
                silence_frames = 0
            elif speech_started:
                silence_frames += 1
                utterance_buffer.append(frame)   # include trailing silence for natural pause

                if silence_frames >= SILENCE_THRESHOLD:
                    # Utterance complete — process it
                    raw_audio = b"".join(utterance_buffer)
                    utterance_buffer.clear()
                    speech_started = False
                    silence_frames = 0
                    self.state = WorkerState.PROCESSING

                    # Run pipeline (non-blocking — allows next utterance to queue)
                    asyncio.create_task(self._process_utterance(raw_audio))

    # ── STT → LLM → TTS Pipeline ──────────────────────────────────────────

    async def _process_utterance(self, raw_audio: bytes) -> None:
        """
        Single turn of the conversation pipeline.
        Fully streaming: each component starts before the previous finishes.
        """
        turn_start = time.monotonic()
        self._interrupt.clear()

        try:
            # ── 1. STT ──
            stt_start = time.monotonic()
            transcript = await self.stt.transcribe(raw_audio)
            stt_ms = (time.monotonic() - stt_start) * 1000

            if not transcript or not transcript.strip():
                self.state = WorkerState.IDLE
                return

            logger.info(f"[STT] call={self.call_id} text='{transcript[:80]}' latency={stt_ms:.0f}ms")
            await MemoryEngine.add_interaction(self.call_id, "User", transcript)

            # ── 2. LLM Streaming ──
            llm_start = time.monotonic()
            self.state = WorkerState.SPEAKING
            full_response_text = []

            # Build prompt with persona + memory context
            company_config = self.ctx.company_config if self.ctx else {}
            prompt = await self._build_prompt(transcript, company_config)

            # ── 3. Token streaming → TTS streaming (pipelined) ──
            async for tts_chunk in self._stream_llm_to_tts(prompt, full_response_text):
                if self._interrupt.is_set():
                    logger.info(f"[AIWorker] Pipeline interrupted mid-stream")
                    break
                await self._audio_out_q.put(tts_chunk)

            llm_tts_ms = (time.monotonic() - llm_start) * 1000
            response_text = "".join(full_response_text)
            logger.info(f"[LLM+TTS] call={self.call_id} latency={llm_tts_ms:.0f}ms text='{response_text[:60]}'")

            await MemoryEngine.add_interaction(self.call_id, "AI", response_text)

            # Update turn stats
            if self.ctx:
                self.ctx.turn_count += 1
                e2e_ms = (time.monotonic() - turn_start) * 1000
                self.ctx.total_latency_ms += e2e_ms
                logger.info(
                    f"[AIWorker] Turn {self.ctx.turn_count} complete | "
                    f"E2E={e2e_ms:.0f}ms | STT={stt_ms:.0f}ms"
                )

        except Exception as e:
            logger.error(f"[AIWorker] Pipeline error: {e}", exc_info=True)
        finally:
            if self.state == WorkerState.SPEAKING and not self._interrupt.is_set():
                self.state = WorkerState.IDLE

    async def _stream_llm_to_tts(
        self,
        prompt: str,
        response_accumulator: list[str],
    ) -> AsyncIterator[bytes]:
        """
        Core streaming fusion: LLM token stream → sentence boundary detection
        → TTS chunk stream.

        Yields audio chunks as soon as each sentence is complete —
        typically <500ms to first audio byte.
        """
        sentence_buffer = ""
        SENTENCE_END = {".", "!", "?", ":", "\n"}

        async for token in self.llm.stream(prompt):
            if self._interrupt.is_set():
                return
            response_accumulator.append(token)
            sentence_buffer += token

            # Flush to TTS at sentence boundaries for natural prosody
            # and minimal buffering latency
            if token[-1:] in SENTENCE_END and len(sentence_buffer.strip()) > 8:
                sentence = sentence_buffer.strip()
                sentence_buffer = ""
                async for audio_chunk in self.tts.synthesize_stream(sentence):
                    if self._interrupt.is_set():
                        return
                    yield audio_chunk

        # Flush any remaining buffer
        if sentence_buffer.strip() and not self._interrupt.is_set():
            async for audio_chunk in self.tts.synthesize_stream(sentence_buffer.strip()):
                if self._interrupt.is_set():
                    return
                yield audio_chunk

    # ── Egress: Audio Out Queue → Room ────────────────────────────────────

    async def _egress_loop(self) -> None:
        """
        Drains the audio output queue and publishes to LiveKit room.
        Runs independently to prevent egress from blocking ingress.
        """
        while self._active:
            try:
                chunk = await asyncio.wait_for(self._audio_out_q.get(), timeout=1.0)
                await self._publish_audio(chunk)
                self._audio_out_q.task_done()
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"[AIWorker] Egress error: {e}")

    async def _publish_audio(self, audio: bytes) -> None:
        """
        Publish audio to LiveKit room.
        In production: use LiveKit Python SDK room.local_participant.publish_track()
        For WebSocket path: push to Redis pub/sub → BeyondFAANG egress loop.
        """
        try:
            from app.voice.core.event_bus.redis_bus import EventBus
            bus = EventBus(url=settings.REDIS_URL if hasattr(settings, "REDIS_URL") else "redis://localhost:6379/0")
            await bus.publish("audio_out", {
                "session_id": self.call_id,
                "audio": audio.hex(),
            })
        except Exception as e:
            logger.error(f"[AIWorker] Audio publish failed: {e}")

    # ── Interrupt Handling ─────────────────────────────────────────────────

    async def _trigger_interrupt(self) -> None:
        """Signal all streaming tasks to stop immediately."""
        self._interrupt.set()
        # Clear the audio output queue to stop pending TTS chunks
        while not self._audio_out_q.empty():
            try:
                self._audio_out_q.get_nowait()
            except asyncio.QueueEmpty:
                break
        # Signal LiveKit to clear audio buffer (for WebSocket path)
        try:
            from app.voice.core.event_bus.redis_bus import EventBus
            bus = EventBus(url="redis://localhost:6379/0")
            await bus.publish("stop_playback", {"session_id": self.call_id})
        except Exception:
            pass

    # ── Greeting & Keepalive ──────────────────────────────────────────────

    async def _speak_greeting(self) -> None:
        """Synthesize and play greeting on call connect."""
        await asyncio.sleep(0.3)   # Brief settle time
        greeting = self._get_greeting()
        async for chunk in self.tts.synthesize_stream(greeting):
            await self._audio_out_q.put(chunk)

    def _get_greeting(self) -> str:
        if self.ctx and self.ctx.company_config:
            name = self.ctx.company_config.get("name", "AI Assistant")
            return f"Hello! You've reached {name}. How can I help you today?"
        return "Hello! You've reached AI BPO. How can I help you today?"

    async def _keepalive_loop(self) -> None:
        """Re-engage after prolonged silence."""
        SILENCE_TIMEOUT = 8.0
        last_active = time.monotonic()
        while self._active:
            await asyncio.sleep(1.0)
            if (
                self.state == WorkerState.IDLE
                and (time.monotonic() - last_active) > SILENCE_TIMEOUT
            ):
                asyncio.create_task(self._speak_re_engage())
                last_active = time.monotonic()

    async def _speak_re_engage(self) -> None:
        async for chunk in self.tts.synthesize_stream("Are you still there? Take your time."):
            await self._audio_out_q.put(chunk)

    # ── Context & Prompt ──────────────────────────────────────────────────

    async def _load_context(self) -> CallContext:
        """Load call state and company config from Redis."""
        try:
            raw = await redis_client.get(f"call:state:{self.call_id}")
            if raw:
                state = json.loads(raw)
                company_id = state.get("company_id", "")
                # Load company config
                cfg_raw = await redis_client.get(f"company:config:{company_id}")
                company_config = json.loads(cfg_raw) if cfg_raw else {}
                return CallContext(
                    call_id=self.call_id,
                    company_id=company_id,
                    did=state.get("did", ""),
                    caller=state.get("caller", ""),
                    company_config=company_config,
                )
        except Exception as e:
            logger.warning(f"[AIWorker] Context load failed: {e}")
        return CallContext(call_id=self.call_id, company_id="", did="", caller="")

    async def _build_prompt(self, user_text: str, company_config: dict) -> str:
        """Build the LLM prompt with memory context."""
        history = await MemoryEngine.get_short_memory(self.call_id) or []
        history_str = "\n".join(
            f"{h['role']}: {h['content']}" for h in history[-6:]   # Last 3 turns
        ) if history else "No prior conversation."

        name = company_config.get("name", "AI BPO Agent")
        tone = company_config.get("tone", "professional and helpful")
        goal = company_config.get("goal", "customer support")

        return f"""You are {name}, an AI {goal} agent.
Tone: {tone}.
Be concise — responses under 2 sentences where possible.
Conversation so far:
{history_str}

Customer: {user_text}
Agent:"""

    async def _cleanup(self) -> None:
        """Release resources on call end."""
        try:
            await self.stt.close()
        except Exception:
            pass
        try:
            await self.tts.close()
        except Exception:
            pass
        logger.info(f"[AIWorker] Cleanup complete for {self.call_id}")
