import logging
from fastapi import APIRouter, WebSocket
from app.ws.call_handler import call_ws

router = APIRouter()
logger = logging.getLogger(__name__)

@router.websocket("/ws/media-stream")
async def twilio_media_stream(websocket: WebSocket):
    """
    WebSocket endpoint to handle Twilio Media Streams (WebRTC/Audio).
    Delegates immediately to the real-time FAANG streaming pipeline.
    """
    # In a real scenario, Twilio sends the CallSid in the first 'start' frame.
    # For now, we generate a mock call_id or rely on the pipeline to extract it.
    # To keep the signature clean, we pass a temporary ID and let the pipeline 
    # extract the real stream_sid/call_sid from the JSON payload.
    await call_ws(websocket, call_id="incoming-twilio-stream")
