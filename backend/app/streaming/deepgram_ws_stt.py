"""
app/streaming/deepgram_ws_stt.py
=================================
Deepgram PERSISTENT WebSocket STT — Frame-Level Streaming

THIS is the difference between 300ms and 800ms latency.

REST API path:  buffer audio → HTTP POST → wait → get transcript = 300-400ms
WebSocket path: stream 20ms frames → get partial results in 80-120ms

Key features:
  - Single persistent WS connection per call (no reconnect overhead)
  - Interim results fed to LLM speculatively (parallel processing)
  - Endpointing: 200ms silence = utterance end
  - Automatic reconnect with exponential backoff
  - utterance_end_ms: force flush after 1s (handles trailing speech)
"""

import asyncio
import json
import logging
import time
from typing import AsyncIterator, Callable, Optional

import websockets
from websockets.exceptions import ConnectionClosedError, ConnectionClosedOK

from app.core.config import settings

logger = logging.getLogger(__name__)

DEEPGRAM_WS = "wss://api.deepgram.com/v1/listen"

# Tuned for Indian English phone calls (8kHz mulaw)
DEEPGRAM_WS_PARAMS = (
    "model=nova-2"
    "&smart_format=true"
    "&punctuate=true"
    "&interim_results=true"      # ← KEY: partial results every ~80ms
    "&endpointing=200"           # 200ms silence = utterance done
    "&utterance_end_ms=1000"     # Force flush after 1s max
    "&encoding=mulaw"
    "&sample_rate=8000"
    "&channels=1"
    "&language=en-IN"
    "&vad_events=true"           # VAD events from Deepgram (backup)
    "&no_delay=true"             # Minimize server-side buffering
)


class DeepgramWSSTT:
    """
    Persistent WebSocket STT client for a single call.
    
    Usage:
        stt = DeepgramWSSTT(call_id, on_final=handle_transcript)
        async with stt:
            # stream audio frames
            await stt.send_audio(frame_bytes)
    """

    def __init__(
        self,
        call_id: str,
        on_final: Optional[Callable[[str, float], None]] = None,
        on_interim: Optional[Callable[[str], None]] = None,
    ):
        self.call_id     = call_id
        self.on_final    = on_final      # callback(transcript, confidence)
        self.on_interim  = on_interim    # callback(partial_text)
        self._api_key    = settings.DEEPGRAM_API_KEY or ""
        self._ws         = None
        self._connected  = False
        self._receiver_task: Optional[asyncio.Task] = None
        self._reconnect_attempts = 0
        self._max_reconnects     = 3

    # ── Context manager ────────────────────────────────────────────────────

    async def __aenter__(self):
        await self.connect()
        return self

    async def __aexit__(self, *_):
        await self.close()

    # ── Connection management ──────────────────────────────────────────────

    async def connect(self) -> bool:
        """Establish persistent WebSocket to Deepgram."""
        if not self._api_key:
            logger.warning("[WS-STT] No DEEPGRAM_API_KEY — mock mode")
            self._connected = False
            return False

        url = f"{DEEPGRAM_WS}?{DEEPGRAM_WS_PARAMS}"
        headers = {"Authorization": f"Token {self._api_key}"}

        try:
            self._ws = await websockets.connect(
                url,
                additional_headers=headers,
                ping_interval=20,
                ping_timeout=10,
                max_size=10 * 1024 * 1024,  # 10MB
            )
            self._connected = True
            self._reconnect_attempts = 0

            # Start receiver task
            self._receiver_task = asyncio.create_task(
                self._receive_loop(), name=f"stt-recv-{self.call_id}"
            )
            logger.info(f"[WS-STT] Connected for call_id={self.call_id}")
            return True

        except Exception as e:
            logger.error(f"[WS-STT] Connection failed: {e}")
            self._connected = False
            return False

    async def _reconnect(self) -> bool:
        """Exponential backoff reconnect."""
        if self._reconnect_attempts >= self._max_reconnects:
            logger.error(f"[WS-STT] Max reconnects reached for {self.call_id}")
            return False

        wait = 2 ** self._reconnect_attempts * 0.5   # 0.5s, 1s, 2s
        self._reconnect_attempts += 1
        logger.warning(f"[WS-STT] Reconnecting in {wait}s (attempt {self._reconnect_attempts})")
        await asyncio.sleep(wait)
        return await self.connect()

    # ── Audio input ────────────────────────────────────────────────────────

    async def send_audio(self, frame: bytes) -> None:
        """
        Send a 20ms audio frame to Deepgram.
        Non-blocking — if WS is not ready, frame is dropped (acceptable for VAD pre-filtered audio).
        """
        if not self._connected or not self._ws:
            return
        try:
            await self._ws.send(frame)
        except (ConnectionClosedError, ConnectionClosedOK):
            logger.warning(f"[WS-STT] WS closed mid-stream — reconnecting")
            self._connected = False
            asyncio.create_task(self._reconnect())
        except Exception as e:
            logger.error(f"[WS-STT] Send error: {e}")

    async def flush_utterance(self) -> None:
        """Force Deepgram to finalize current utterance (send CloseStream)."""
        if self._connected and self._ws:
            try:
                await self._ws.send(json.dumps({"type": "CloseStream"}))
            except Exception:
                pass

    # ── Result receiver ────────────────────────────────────────────────────

    async def _receive_loop(self) -> None:
        """
        Receives transcript results from Deepgram.
        Fires on_interim for partial results (every ~80ms).
        Fires on_final for complete utterances.
        """
        try:
            async for raw in self._ws:
                if isinstance(raw, bytes):
                    continue  # Binary keepalive — skip
                try:
                    msg = json.loads(raw)
                    await self._handle_message(msg)
                except json.JSONDecodeError:
                    pass
        except (ConnectionClosedOK, ConnectionClosedError):
            logger.info(f"[WS-STT] Connection closed for {self.call_id}")
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"[WS-STT] Receiver error: {e}")
        finally:
            self._connected = False

    async def _handle_message(self, msg: dict) -> None:
        msg_type = msg.get("type")

        if msg_type == "Results":
            channel = msg.get("channel", {})
            alts    = channel.get("alternatives", [{}])
            if not alts:
                return

            transcript  = alts[0].get("transcript", "").strip()
            confidence  = alts[0].get("confidence", 0.0)
            is_final    = msg.get("is_final", False)
            speech_final = msg.get("speech_final", False)

            if not transcript:
                return

            if is_final or speech_final:
                logger.info(
                    f"[WS-STT] FINAL '{transcript[:60]}' "
                    f"conf={confidence:.2f} call={self.call_id}"
                )
                if self.on_final:
                    await self.on_final(transcript, confidence)
            else:
                # Interim result — useful for speculative LLM prefetch
                if self.on_interim:
                    await self.on_interim(transcript)

        elif msg_type == "UtteranceEnd":
            logger.debug(f"[WS-STT] UtteranceEnd for {self.call_id}")

        elif msg_type == "SpeechStarted":
            logger.debug(f"[WS-STT] Speech started for {self.call_id}")

        elif msg_type == "Metadata":
            logger.debug(f"[WS-STT] Deepgram metadata: {msg.get('model_info', {})}")

    # ── Cleanup ────────────────────────────────────────────────────────────

    async def close(self) -> None:
        self._connected = False
        if self._receiver_task and not self._receiver_task.done():
            self._receiver_task.cancel()
        if self._ws:
            try:
                await self._ws.close()
            except Exception:
                pass
        logger.info(f"[WS-STT] Closed for call_id={self.call_id}")
