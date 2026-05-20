"""
Event publisher — fire-and-forget Kafka events from any service.
Delegates to canonical kafka/producer.py.
"""
import logging
from app.kafka.producer import publish_event

logger = logging.getLogger(__name__)


def publish_call_event(call_id: str, event_type: str, payload: dict):
    """
    Publish a call lifecycle event to the `call_events` Kafka topic.
    Non-blocking — uses kafka-python's internal send queue.
    """
    try:
        event = {
            "call_id": str(call_id),
            "event_type": event_type,
            "payload": payload,
        }
        publish_event("call_events", event, key=str(call_id))
    except Exception as e:
        logger.error("[EventPublisher] Failed to publish %s for call %s: %s", event_type, call_id, e)
