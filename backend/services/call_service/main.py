from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Header, Query
from typing import Optional
import logging
import uuid
from infrastructure.websocket.ws_manager import ws_manager
from services.call_service.services.call_manager import CallOrchestrator, call_registry

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Voice AI Platform - Call Service")

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.websocket("/ws/call")
async def websocket_endpoint(
    websocket: WebSocket, 
    call_id: Optional[str] = Query(None),
    customer_id: Optional[str] = Query(None)
):
    """
    WebSocket ingress for audio streaming from Janus/FreeSWITCH.
    """
    if not call_id:
        call_id = str(uuid.uuid4())
    
    await ws_manager.connect(call_id, websocket)
    
    # Initialize Orchestrator for this call
    # TODO: Fetch customer profile from Redis here
    customer_profile = {"customer_id": customer_id, "name": "Ramesh"} # Mock profile
    orchestrator = CallOrchestrator(call_id, customer_profile)
    call_registry[call_id] = orchestrator
    
    # Start the parallel pipeline in the background
    pipeline_task = asyncio.create_task(orchestrator.start_call_pipeline())
    
    try:
        while True:
            # Receive binary audio audio chunks (8kHz MULAW/WAV)
            data = await websocket.receive_bytes()
            await orchestrator.receive_audio_chunk(data)
    except WebSocketDisconnect:
        ws_manager.disconnect(call_id, websocket)
        orchestrator.is_active = False
        del call_registry[call_id]
        logger.info(f"Call {call_id} disconnected.")
    except Exception as e:
        logger.error(f"Error in call {call_id}: {e}")
        ws_manager.disconnect(call_id, websocket)

if __name__ == "__main__":
    import uvicorn
    import asyncio
    uvicorn.run(app, host="0.0.0.0", port=8001)
