"""
Kafka Topic Initialization Script
Run once at startup to ensure all required topics exist with correct settings.
Usage: python -m app.kafka.init_topics
"""
import os
import logging
from kafka.admin import KafkaAdminClient, NewTopic
from kafka.errors import TopicAlreadyExistsError

from app.core.config import settings

logger = logging.getLogger(__name__)

KAFKA_BROKER = settings.KAFKA_BOOTSTRAP_SERVERS

TOPICS = [
    NewTopic(name="call_events",    num_partitions=12, replication_factor=1),
    NewTopic(name="ai_logs",        num_partitions=4,  replication_factor=1),
    NewTopic(name="webhook_events", num_partitions=4,  replication_factor=1),
    NewTopic(name="sms_events",     num_partitions=4,  replication_factor=1),
    NewTopic(name="billing_events", num_partitions=4,  replication_factor=1),
]


def init_topics():
    """Initialize Kafka topics with FAANG-grade error handling."""
    try:
        admin = KafkaAdminClient(
            bootstrap_servers=KAFKA_BROKER,
            request_timeout_ms=5000,
            connections_max_idle_ms=9000
        )
        existing = set(admin.list_topics())
        new_topics = [t for t in TOPICS if t.name not in existing]

        if new_topics:
            admin.create_topics(new_topics=new_topics, validate_only=False)
            for t in new_topics:
                logger.info(f"[Kafka] Created topic: {t.name} (partitions={t.num_partitions})")
        else:
            logger.info("[Kafka] All topics already exist")

        admin.close()
    except TopicAlreadyExistsError:
        logger.debug("[Kafka] Topics already exist — skipping.")
    except Exception as e:
        logger.warning(f"[Kafka] Could not initialize topics: {type(e).__name__}: {e}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    init_topics()
