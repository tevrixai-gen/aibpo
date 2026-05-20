import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base

# app/models/ai_tool_call.py

class AIToolCall(Base):
    __tablename__ = "ai_tool_calls"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    call_id = Column(UUID(as_uuid=True), ForeignKey("calls.id"))
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"))
    tool_name = Column(String(255))
    tool_type = Column(String(100))
    tool_input = Column(JSONB)
    tool_output = Column(JSONB)
    execution_time_ms = Column(Integer)
    success = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
