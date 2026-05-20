import asyncio
import logging
from fastapi import WebSocket, WebSocketDisconnect

from app.services.memory_engine import MemoryEngine
from app.queue.kafka_producer import KafkaProducerService

logger = logging.getLogger(__name__)

# Singleton producer — created once, reused across calls
_kafka_producer = KafkaProducerService()


from app.voice.beyond_faang_orchestrator import BeyondFAANGOrchestrator

async def call_ws(websocket: WebSocket, call_id: str):
    """
    REAL-TIME LAYER: Connects FreeSWITCH/WebRTC directly to the streaming AI pipeline.
    Uses the Beyond-FAANG Orchestrator for sub-700ms latency and real-time barge-in.
    """
    await websocket.accept()
    logger.info(f"[WS] Connected — call_id={call_id}")

    orchestrator = BeyondFAANGOrchestrator(call_id, websocket)
    try:
        await orchestrator.run()

    except WebSocketDisconnect:
        logger.info(f"[WS] Disconnected — call_id={call_id}")
    except Exception as e:
        logger.error(f"[WS] Error on call {call_id}: {e}")
    finally:
        await _emit_call_ended(call_id)


async def _emit_call_ended(call_id: str):
    """
    Closure event: fetches Redis short-term memory and publishes
    a call_ended event to Kafka for async downstream processing.
    """
    try:
        transcript = await MemoryEngine.get_short_memory(call_id)

        _kafka_producer.send(
            topic="call_events",
            data={
                "event_type": "call_ended",
                "call_id": call_id,
                "transcript": transcript,
            },
            key=call_id,
        )
        logger.info(f"[WS] call_ended event published — call_id={call_id}")
    except Exception as e:
        logger.error(f"[WS] Failed to emit call_ended for {call_id}: {e}")
