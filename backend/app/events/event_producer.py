from app.queue.kafka_producer import KafkaProducerService
import logging

logger = logging.getLogger(__name__)

producer = KafkaProducerService()

def publish_event(event_type: str, payload: dict):
    try:
        producer.send("events", {
            "type": event_type,
            "data": payload
        })
    except Exception as e:
        logger.error(f"Failed to publish event {event_type}: {e}")
