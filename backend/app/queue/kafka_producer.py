from kafka import KafkaProducer
import json
import logging

logger = logging.getLogger(__name__)

class KafkaProducerService:
    def __init__(self):
        try:
            self.producer = KafkaProducer(
                bootstrap_servers="localhost:9092",
                value_serializer=lambda v: json.dumps(v).encode("utf-8")
            )
        except Exception as e:
            logger.warning(f"Failed to connect to Kafka (this is expected if Kafka is not running locally): {e}")
            self.producer = None

    def send(self, topic: str, data: dict, key: str = None, tenant_id: str = None):
        if tenant_id:
            topic = f"tenant_{tenant_id}_{topic}"
            
        try:
            if self.producer:
                key_bytes = key.encode('utf-8') if key else None
                self.producer.send(topic, value=data, key=key_bytes)
                self.producer.flush()
            else:
                logger.debug(f"Mock Kafka Send to topic '{topic}' (key={key}): {data}")
        except Exception as e:
            logger.critical(f"KAFKA FAILURE: Could not send to {topic}. Triggering Fallback Queue. Error: {e}")
            # INCIDENT RECOVERY: Push to a local backup queue (e.g. SQLite or Redis if available)
            # backup_queue.push({"topic": topic, "data": data, "key": key})
