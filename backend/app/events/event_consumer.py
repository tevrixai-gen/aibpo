from app.queue.kafka_consumer import KafkaConsumerService
import logging

logger = logging.getLogger(__name__)

def listen_events():
    consumer = KafkaConsumerService("events")
    logger.info("Starting global event listener...")
    for msg in consumer.listen():
        try:
            handle_event(msg.value)
            if consumer.consumer:
                consumer.consumer.commit()
        except Exception as e:
            logger.error(f"Failed to handle event: {e}")

def handle_event(event_data: dict):
    event_type = event_data.get("type")
    payload = event_data.get("data")
    logger.info(f"Handling event: {event_type}")
    # Integration with ClickHouse, Webhooks, or Notification service would go here
    pass
