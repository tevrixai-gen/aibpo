# app/core/events.py
from enum import Enum
from typing import Any, Dict, Optional
import logging
from app.kafka.producer import publish_event

logger = logging.getLogger(__name__)

class SystemEvents(str, Enum):
    # Auth & Identity
    USER_LOGIN = "auth.user_login"
    COMPANY_REGISTERED = "auth.company_registered"
    
    # Call Lifecycle
    CALL_INITIATED = "call.initiated"
    CALL_CONNECTED = "call.connected"
    CALL_COMPLETED = "call.completed"
    CALL_FAILED = "call.failed"
    
    # Knowledge & RAG
    KNOWLEDGE_UPLOADED = "knowledge.uploaded"
    KNOWLEDGE_PROCESSED = "knowledge.processed"
    SANDBOX_TEST_RUN = "knowledge.sandbox_test"
    
    # Lead Intelligence
    LEAD_SCORE_UPDATED = "lead.score_updated"
    LEAD_QUALIFIED = "lead.qualified"
    LEAD_REJECTED = "lead.rejected"
    
    # Billing & Usage
    USAGE_RECORDED = "billing.usage_recorded"
    CREDIT_LOW = "billing.credit_low"
    CREDIT_EXHAUSTED = "billing.credit_exhausted"
    
    # System
    HEALTH_ALERT = "system.health_alert"
    CONFIG_CHANGED = "system.config_changed"

class EventBus:
    @staticmethod
    def emit(event_type: SystemEvents, payload: Dict[str, Any], key: str = None) -> bool:
        """
        FAANG-grade Event Emitter.
        Broadcasting system-wide events via Kafka for decoupled processing.
        """
        try:
            # Add metadata to all events
            import time
            from uuid import uuid4
            
            event_payload = {
                "event_id": str(uuid4()),
                "timestamp": time.time(),
                "event_type": event_type.value,
                "data": payload
            }
            
            success = publish_event(topic=event_type.value, payload=event_payload, key=key)
            
            if success:
                logger.debug(f"[EventBus] Emitted {event_type.value}")
            else:
                logger.warning(f"[EventBus] Failed to emit {event_type.value} - Mock Logged")
                
            return success
        except Exception as e:
            logger.error(f"[EventBus] Critical failure emitting {event_type.value}: {e}")
            return False
