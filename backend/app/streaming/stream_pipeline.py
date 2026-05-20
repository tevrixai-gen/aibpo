"""
Full-duplex real-time streaming pipeline.

Audio flow (Twilio Media Streams compatible):
  WebSocket JSON → STT → Intelligence Loop → TTS → WebSocket JSON
"""
import asyncio
import json
import logging
import base64
from fastapi import WebSocket, WebSocketDisconnect

from app.streaming.echo_guard import EchoGuard
from app.services.response_engine import generate_response
from app.services.memory_engine import MemoryEngine
from app.services.stt_service import stt_stream
from app.services.tts_service import tts_stream
from app.core.redis import redis_client

logger = logging.getLogger(__name__)

SILENCE_TIMEOUT = 4.0
SILENCE_WAKEUP = "Are you still there? Take your time."

async def full_duplex(call_id: str, websocket: WebSocket):
    """
    Main streaming loop — runs for the lifetime of the call.
    Parses Twilio Media Streams JSON.
    """
    logger.info("[Pipeline] Starting full_duplex for call_id=%s", call_id)
    company_config = await _load_company_config(call_id)
    stream_sid = None

    while True:
        try:
            # 1. Wait for next text frame with silence timeout
            raw_msg: str = await asyncio.wait_for(
                websocket.receive_text(),
                timeout=SILENCE_TIMEOUT,
            )
            
            data = json.loads(raw_msg)
            event_type = data.get("event")

            if event_type == "start":
                stream_sid = data.get("start", {}).get("streamSid")
                logger.info(f"[Pipeline] Stream started: {stream_sid}")
                continue
                
            elif event_type == "media":
                # Extract base64 payload
                payload_b64 = data.get("media", {}).get("payload")
                if not payload_b64:
                    continue
                    
                # Decode to raw bytes
                raw_audio = base64.b64decode(payload_b64)

                # 2. Echo guard — suppress STT while TTS is speaking
                if not await EchoGuard.can_process_stt(call_id):
                    continue

                # 3. Speech → Text
                text = await stt_stream(raw_audio)
                if not text or not text.strip():
                    continue

                logger.info("[STT] call=%s text='%s'", call_id, text[:80])

                # 4. Intelligence loop
                response = await generate_response(call_id, text, company_config)
                logger.info("[LLM] call=%s response='%s'", call_id, response[:80])

                # 5. Update short-term memory
                await MemoryEngine.add_interaction(call_id, "User", text)
                await MemoryEngine.add_interaction(call_id, "AI", response)

                # 6. TTS → stream audio back token by token
                async for audio_chunk in tts_stream(response):
                    await EchoGuard.mark_tts(call_id, duration_ms=500)
                    
                    # Pack back into Twilio JSON
                    outbound_msg = {
                        "event": "media",
                        "streamSid": stream_sid,
                        "media": {
                            "payload": base64.b64encode(audio_chunk).decode("utf-8")
                        }
                    }
                    await websocket.send_text(json.dumps(outbound_msg))
                    
            elif event_type == "stop":
                logger.info(f"[Pipeline] Stream stopped by Twilio for {call_id}")
                break

        except asyncio.TimeoutError:
            logger.info("[Pipeline] Silence on call=%s — re-engaging", call_id)
            if stream_sid:
                async for audio_chunk in tts_stream(SILENCE_WAKEUP):
                    await EchoGuard.mark_tts(call_id, duration_ms=500)
                    outbound_msg = {
                        "event": "media",
                        "streamSid": stream_sid,
                        "media": {
                            "payload": base64.b64encode(audio_chunk).decode("utf-8")
                        }
                    }
                    await websocket.send_text(json.dumps(outbound_msg))

        except WebSocketDisconnect:
            logger.info("[Pipeline] WebSocket disconnected for %s", call_id)
            break
        except Exception as e:
            logger.error("[Pipeline] Fatal error on call=%s: %s", call_id, e)
            break


async def _load_company_config(call_id: str) -> dict:
    """Load company config from Redis, fall back to defaults."""
    try:
        raw = await redis_client.get(f"call:config:{call_id}")
        if raw:
            return json.loads(raw)
    except Exception as e:
        logger.warning("[Pipeline] Could not load config from Redis: %s", e)

    return {
        "name": "AI BPO Agent",
        "tone": "professional and helpful",
        "goal": "customer_support",
    }
