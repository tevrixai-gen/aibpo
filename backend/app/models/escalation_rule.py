import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base

# app/models/escalation_rule.py

class EscalationRule(Base):
    __tablename__ = "escalation_rules"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"))
    rule_name = Column(String(255))
    trigger_type = Column(String(100))
    trigger_value = Column(String(255))
    priority = Column(Integer, default=1)
    escalation_type = Column(String(100))
    queue_id = Column(UUID(as_uuid=True), ForeignKey("escalation_queues.id"))
    fallback_channel = Column(String(100))
    is_active = Column(Boolean, default=True)
