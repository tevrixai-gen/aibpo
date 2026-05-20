"""
app/kafka/consumer.py — importable wrapper around AIOKafkaConsumer.
Does NOT run anything at module level (no bare loops).
The actual running loop lives in stream_workers/stream_consumer.py.
"""
from app.core.config import settings


def make_consumer(topics: list[str], group_id: str):
    """
    Factory for AIOKafkaConsumer.
    Call `await consumer.start()` before iterating.
    """
    from aiokafka import AIOKafkaConsumer
    import json

    return AIOKafkaConsumer(
        *topics,
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
        group_id=group_id,
        enable_auto_commit=False,
        auto_offset_reset="earliest",
        value_deserializer=lambda m: json.loads(m.decode("utf-8")),
    )