from fastapi import WebSocket
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)

class ConnectionManager:
    def __init__(self):
        # Maps call_id to a list of active WebSockets (usually one for audio ingress, one for signal)
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, call_id: str, websocket: WebSocket):
        await websocket.accept()
        if call_id not in self.active_connections:
            self.active_connections[call_id] = []
        self.active_connections[call_id].append(websocket)
        logger.info(f"New connection established for call_id: {call_id}")

    def disconnect(self, call_id: str, websocket: WebSocket):
        if call_id in self.active_connections:
            self.active_connections[call_id].remove(websocket)
            if not self.active_connections[call_id]:
                del self.active_connections[call_id]
        logger.info(f"Connection closed for call_id: {call_id}")

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast_to_call(self, call_id: str, message: dict):
        """Broadcasts a JSON message to all sockets associated with a specific call."""
        if call_id in self.active_connections:
            for connection in self.active_connections[call_id]:
                await connection.send_json(message)

    async def stream_audio_chunk(self, call_id: str, audio_chunk: bytes):
        """Streams raw audio data to the connected telecom gateway."""
        if call_id in self.active_connections:
            for connection in self.active_connections[call_id]:
                await connection.send_bytes(audio_chunk)

ws_manager = ConnectionManager()
