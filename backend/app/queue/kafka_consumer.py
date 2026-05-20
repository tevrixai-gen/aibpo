from kafka import KafkaConsumer
import json
import logging

logger = logging.getLogger(__name__)

class KafkaConsumerService:
    def __init__(self, topic: str):
        self.topic = topic
        try:
            self.consumer = KafkaConsumer(
                topic,
                bootstrap_servers="localhost:9092",
                value_deserializer=lambda m: json.loads(m.decode("utf-8")),
                group_id="workers",
                enable_auto_commit=False
            )
        except Exception as e:
            logger.warning(f"Failed to connect to Kafka (this is expected if Kafka is not running locally): {e}")
            self.consumer = None

    def listen(self):
        if self.consumer:
            for msg in self.consumer:
                yield msg
        else:
            logger.debug(f"Mock Kafka Listen on topic '{self.topic}' (yielding nothing)")
            # In a real environment, this would block and yield messages
            return
