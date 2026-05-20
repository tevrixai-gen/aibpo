import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base

# app/models/callback_request.py

class CallbackRequest(Base):
    __tablename__ = "callback_requests"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"))
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id"))
    call_id = Column(UUID(as_uuid=True), ForeignKey("calls.id"))
    phone_number = Column(String(30), nullable=False)
    callback_reason = Column(Text)
    callback_status = Column(String(50), default="pending")
    scheduled_at = Column(DateTime)
    assigned_agent_id = Column(UUID(as_uuid=True), ForeignKey("human_agents.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
