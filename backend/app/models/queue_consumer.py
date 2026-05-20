import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base

# app/models/queue_consumer.py

class QueueConsumer(Base):
    __tablename__ = "queue_consumers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    worker_node_id = Column(UUID(as_uuid=True), ForeignKey("worker_nodes.id"))
    topic_name = Column(String(255), nullable=False)
    consumer_group = Column(String(255), nullable=False)
    partition_number = Column(Integer, default=0)
    offset_number = Column(BigInteger, default=0)
    lag_count = Column(Integer, default=0)
    status = Column(String(50), default="running")
    last_consumed_at = Column(DateTime)
