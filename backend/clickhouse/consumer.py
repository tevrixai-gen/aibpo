from app.queue.kafka_consumer import KafkaConsumerService
import logging

logger = logging.getLogger(__name__)

def insert_clickhouse(data: dict):
    # Simulated ClickHouse insertion
    logger.info(f"Inserted into ClickHouse: {data}")

def consume():
    consumer = KafkaConsumerService("events")
    logger.info("Starting ClickHouse Kafka consumer...")
    for msg in consumer.listen():
        try:
            insert_clickhouse(msg.value)
            if consumer.consumer:
                consumer.consumer.commit()
        except Exception as e:
            logger.error(f"ClickHouse consumer failed: {e}")

if __name__ == "__main__":
    consume()
