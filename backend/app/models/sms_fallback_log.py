import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base

# app/models/sms_fallback_log.py

class SmsFallbackLog(Base):
    __tablename__ = "sms_fallback_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"))
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id"))
    call_id = Column(UUID(as_uuid=True), ForeignKey("calls.id"))
    phone_number = Column(String(30))
    message_body = Column(Text)
    delivery_status = Column(String(50), default="pending")
    sent_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
