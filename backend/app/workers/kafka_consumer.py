import json
import logging
from kafka import KafkaConsumer
from app.workers.clickhouse_writer import batch_insert_events
import os

logger = logging.getLogger(__name__)

KAFKA_BROKER = os.environ.get("KAFKA_BROKER", "localhost:9092")
BATCH_SIZE = 1000

def run_consumer():
    """
    Kafka consumer worker that reads call events and batches them into ClickHouse.
    """
    try:
        consumer = KafkaConsumer(
            "call_events",
            bootstrap_servers=KAFKA_BROKER,
            value_deserializer=lambda m: json.loads(m.decode("utf-8")),
            group_id="clickhouse_writer_group",
            auto_offset_reset="earliest"
        )
        
        logger.info("Started Kafka consumer for ClickHouse batched writes...")
        
        batch = []
        for message in consumer:
            batch.append(message.value)
            
            if len(batch) >= BATCH_SIZE:
                batch_insert_events(batch)
                batch.clear()
                
    except Exception as e:
        logger.error(f"Error in Kafka consumer worker: {e}")

if __name__ == "__main__":
    run_consumer()
