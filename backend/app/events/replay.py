from app.queue.kafka_consumer import KafkaConsumerService
import logging

logger = logging.getLogger(__name__)

class EventReplayService:
    @staticmethod
    def replay(call_id: str):
        consumer = KafkaConsumerService("events")
        logger.info(f"Starting event replay for call_id: {call_id}")
        
        # In a real environment we would seek to the beginning of the topic/partition
        for msg in consumer.listen():
            data = msg.value.get("data", {})
            if data.get("call_id") == call_id:
                logger.info(f"Replaying event: {msg.value}")
                # Re-process logic here
                # EventReplayService.process_event(msg.value)
