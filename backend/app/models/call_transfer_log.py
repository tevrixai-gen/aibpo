import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base

# app/models/call_transfer_log.py

class CallTransferLog(Base):
    __tablename__ = "call_transfer_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    call_id = Column(UUID(as_uuid=True), ForeignKey("calls.id"), nullable=False)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    source_type = Column(String(50), nullable=False)
    target_type = Column(String(50), nullable=False)
    source_agent_id = Column(UUID(as_uuid=True), nullable=True)
    target_agent_id = Column(UUID(as_uuid=True), nullable=True)
    transfer_mode = Column(String(50), default="warm_transfer")
    transfer_reason = Column(Text)
    transfer_status = Column(String(50), default="pending")
    sip_call_id = Column(String(255))
    transferred_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
