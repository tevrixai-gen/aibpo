import json
import logging
from app.kafka.producer import publish_event
from app.kafka.topics import CALL_INTENT_DETECTED, CALL_SENTIMENT_DETECTED
from app.core.redis import redis_client

logger = logging.getLogger(__name__)

class IntentWorker:
    @staticmethod
    async def process_event(payload: dict):
        """
        Consumes from call.audio.transcribed
        Produces to call.intent.detected
        """
        call_id = payload.get("call_id")
        transcript = payload.get("transcript", "")
        
        logger.info(f"Processing Intent for call {call_id}: {transcript}")
        
        # Update worker health
        await redis_client.set(f"worker:health:intent_worker", "healthy", ex=60)
        
        # Placeholder for Intent Detection Logic (e.g., using GPT or specialized model)
        intent = "general_inquiry"
        if "billing" in transcript.lower():
            intent = "billing_issue"
        elif "cancel" in transcript.lower():
            intent = "cancellation_request"
            
        detected_intent = {
            "call_id": call_id,
            "intent": intent,
            "confidence": 0.85,
            "transcript": transcript
        }
        
        # Publish to next topic in chain: call.intent.detected
        publish_event(CALL_INTENT_DETECTED, detected_intent)
        
        # Also store in Redis for quick access
        await redis_client.set(f"call:intent:{call_id}", intent)
        
        return detected_intent
