from app.kafka.producer import publish_event
from app.kafka.topics import CALL_RESPONSE_GENERATED
from app.core.redis import redis_client
import logging
import json

logger = logging.getLogger(__name__)

class LLMWorker:
    @staticmethod
    async def process_event(payload: dict):
        """
        Consumes from call.compliance.detected
        Produces to call.response.generated
        """
        call_id = payload.get("call_id")
        
        logger.info(f"Processing LLM for call {call_id}")
        
        # Update worker health
        await redis_client.set(f"worker:health:llm_worker", "healthy", ex=60)
        
        # 1. Fetch context from Redis if needed
        state_json = await redis_client.get(f"call:state:{call_id}")
        state = json.loads(state_json) if state_json else {}
        
        # 2. Generate Response (Placeholder for LLM call)
        response_text = "Hello! How can I help you today?"
        
        result = {
            "call_id": call_id,
            "response_text": response_text,
            "tokens_used": 50
        }
        
        publish_event(CALL_RESPONSE_GENERATED, result)
        
        # Update Transcript in Redis
        await redis_client.append(f"call:transcript:{call_id}", f"\nAI: {response_text}")
        
        return result