# app/voice/beyond_faang_orchestrator.py

import asyncio
import json
import logging
import base64
import os
from fastapi import WebSocket, WebSocketDisconnect
from app.voice.core.event_bus.redis_bus import EventBus
from app.voice.services.gateway.vad_processor import VADProcessor

logger = logging.getLogger(__name__)

class BeyondFAANGOrchestrator:
    """
    ULTRA REAL-TIME GATEWAY LAYER.
    Bridges Telephony (WebSocket) to the Distributed AI Pipeline (Redis).
    """

    def __init__(self, call_id: str, websocket: WebSocket):
        self.call_id = call_id
        self.websocket = websocket
        self.stream_sid = None
        self.active = True
        
        # Infrastructure
        self.bus = EventBus(url=os.getenv("REDIS_URL", "redis://localhost:6379/0"))
        self.vad = VADProcessor()
        
        # Pipeline State
        self.ai_is_speaking = False
        self.user_is_speaking = False

    async def run(self):
        """Initializes the gateway and starts streaming."""
        logger.info(f"🚀 [Gateway] Starting Beyond-FAANG pipeline for {self.call_id}")
        await self.bus.connect()

        # Start parallel tasks
        tasks = [
            asyncio.create_task(self._audio_ingress_loop()),
            asyncio.create_task(self._audio_egress_loop()),
            asyncio.create_task(self._control_loop())
        ]

        try:
            await asyncio.gather(*tasks)
        except Exception as e:
            logger.error(f"❌ [Gateway] Pipeline Exception: {e}", exc_info=True)
        finally:
            self.active = False
            for t in tasks: t.cancel()
            logger.info(f"🛑 [Gateway] Pipeline stopped for {self.call_id}")

    async def _audio_ingress_loop(self):
        """Receives audio from WebSocket and pushes to distributed pipeline."""
        try:
            while self.active:
                msg = await self.websocket.receive_text()
                data = json.loads(msg)
                
                event = data.get("event")
                if event == "start":
                    self.stream_sid = data.get("start", {}).get("streamSid")
                    logger.info(f"📍 [Gateway] Stream SID: {self.stream_sid}")
                elif event == "media":
                    payload = data.get("media", {}).get("payload")
                    if payload:
                        raw_audio = base64.b64decode(payload)
                        
                        # VAD Check (Sub-5ms)
                        if self.vad.is_speech(raw_audio):
                            # Publish to distributed STT pipeline
                            await self.bus.publish("audio_stream", {
                                "session_id": self.call_id,
                                "audio": raw_audio.hex()
                            })
                elif event == "stop":
                    self.active = False
        except WebSocketDisconnect:
            self.active = False

    async def _audio_egress_loop(self):
        """Listens for synthesized audio from Redis and sends to user."""
        async for msg in self.bus.subscribe("audio_out"):
            if not self.active: break
            
            session_id = msg.get("session_id")
            if session_id != self.call_id: continue

            audio_hex = msg.get("audio")
            if audio_hex and self.stream_sid:
                response_msg = {
                    "event": "media",
                    "streamSid": self.stream_sid,
                    "media": {
                        "payload": base64.b64encode(bytes.fromhex(audio_hex)).decode("utf-8")
                    }
                }
                await self.websocket.send_text(json.dumps(response_msg))
                self.ai_is_speaking = True

    async def _control_loop(self):
        """Handles control signals like 'stop_playback' (barge-in)."""
        async for msg in self.bus.subscribe("stop_playback"):
            if not self.active: break
            
            session_id = msg.get("session_id")
            if session_id != self.call_id: continue

            logger.info(f"🛑 [Gateway] Interrupt received for {self.call_id}. Clearing buffer.")
            if self.stream_sid:
                # Clear Twilio's audio buffer
                await self.websocket.send_text(json.dumps({
                    "event": "clear",
                    "streamSid": self.stream_sid
                }))
            self.ai_is_speaking = False
