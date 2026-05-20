import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base

# app/models/transfer_log.py

class TransferLog(Base):
    __tablename__ = "transfer_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    call_id = Column(UUID(as_uuid=True), ForeignKey("calls.id"))
    escalation_rule_id = Column(UUID(as_uuid=True), ForeignKey("escalation_rules.id"))
    transfer_type = Column(String(100))
    source_agent_type = Column(String(50))
    target_agent_id = Column(UUID(as_uuid=True))
    transfer_status = Column(String(50))
    transfer_reason = Column(Text)
    transferred_at = Column(DateTime, default=datetime.utcnow)
