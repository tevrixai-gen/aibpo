from app.queue.kafka_producer import KafkaProducerService
from app.queue.kafka_consumer import KafkaConsumerService
import logging

logger = logging.getLogger(__name__)
producer = KafkaProducerService()

def push_to_dlq(task: dict, error: Exception):
    try:
        producer.send("dlq", {
            "task": task,
            "error": str(error)
        })
    except Exception as e:
        logger.error(f"Failed to push to DLQ: {e}")

def handle_dlq():
    consumer = KafkaConsumerService("dlq")
    logger.info("Starting DLQ handler consumer...")
    for msg in consumer.listen():
        logger.error(f"DLQ Failure Logged: {msg.value}")
        if consumer.consumer:
            consumer.consumer.commit()
