"""
Canonical Kafka producer — single module used by the entire app.
Reads broker address from settings (never hardcoded).
Gracefully degrades to mock-log if Kafka is unavailable.
"""
import json
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

_producer = None


def _get_producer():
    global _producer
    if _producer is not None:
        return _producer
    try:
        from kafka import KafkaProducer
        _producer = KafkaProducer(
            bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
            value_serializer=lambda v: json.dumps(v).encode("utf-8"),
            key_serializer=lambda k: k.encode("utf-8") if isinstance(k, str) else k,
            acks="all",                # wait for all replicas — durability
            retries=3,
            linger_ms=5,              # micro-batching: 5ms gather window
            batch_size=32768,         # 32 KB batch
            compression_type="lz4",  # low CPU, high throughput
        )
        logger.info("[Kafka] Producer connected to %s", settings.KAFKA_BOOTSTRAP_SERVERS)
    except Exception as e:
        logger.warning("[Kafka] Producer unavailable: %s — events will be mock-logged", e)
        _producer = None
    return _producer


def publish_event(topic: str, payload: dict, key: str = None) -> bool:
    """
    Publish a single event. Non-blocking (fire & forget with linger_ms batching).
    Returns True if sent to broker, False if mocked.
    """
    producer = _get_producer()
    if producer:
        try:
            producer.send(topic, value=payload, key=key)
            return True
        except Exception as e:
            logger.error("[Kafka] Failed to send to %s: %s", topic, e)
            return False
    else:
        logger.debug("[MOCK KAFKA] topic=%s key=%s payload=%s", topic, key, payload)
        return False