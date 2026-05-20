import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base

# app/models/escalation_queue.py

class EscalationQueue(Base):
    __tablename__ = "escalation_queues"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    queue_name = Column(String(255), nullable=False)
    queue_type = Column(String(100), nullable=False)
    priority = Column(Integer, default=1)
    routing_strategy = Column(String(100), default="least_busy")
    max_wait_time_seconds = Column(Integer, default=60)
    overflow_action = Column(String(100), default="callback")
    fallback_channel = Column(String(100), default="whatsapp")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
