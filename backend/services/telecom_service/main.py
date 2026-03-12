import asyncio
import json
import logging
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from core.config import settings

logger = logging.getLogger(__name__)

app = FastAPI(title="Voice AI Platform - Telecom Service")

class JanusBridge:
    """
    Bridge between Janus WebRTC (RTP) and the Call Service (WebSocket).
    Handles 8kHz MULAW audio ↔ WebSocket handoff.
    """
    def __init__(self, call_service_url: str = "ws://localhost:8001/ws/call"):
        self.call_service_url = call_service_url

    async def forward_audio(self, janus_ws: WebSocket, call_id: str):
        """
        Receives RTP chunks from Janus and forwards to the AI pipeline.
        """
        # Connection to the core Call Service pipeline
        import websockets
        async with websockets.connect(f"{self.call_service_url}?call_id={call_id}") as ai_ws:
            
            async def from_janus():
                try:
                    while True:
                        data = await janus_ws.receive_bytes()
                        await ai_ws.send(data)
                except Exception as e:
                    logger.error(f"Janus Ingress Error: {e}")

            async def to_janus():
                try:
                    async for message in ai_ws:
                        # Forward audio chunks (TTS) back to Janus/RTP
                        await janus_ws.send_bytes(message)
                except Exception as e:
                    logger.error(f"Janus Egress Error: {e}")

            await asyncio.gather(from_janus(), to_janus())

bridge = JanusBridge()

@app.websocket("/ws/telecom/{call_id}")
async def telecom_endpoint(websocket: WebSocket, call_id: str):
    """
    Ingress point for Janus WebRTC audio.
    """
    await websocket.accept()
    logger.info(f"Telecom bridge established for call: {call_id}")
    try:
        await bridge.forward_audio(websocket, call_id)
    except WebSocketDisconnect:
        logger.info(f"Telecom bridge disconnected for call: {call_id}")
    except Exception as e:
        logger.error(f"Telecom Bridge Error: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8005)
