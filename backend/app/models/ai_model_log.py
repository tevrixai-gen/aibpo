import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base

# app/models/ai_model_log.py

class AIModelLog(Base):
    __tablename__ = "ai_model_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    call_id = Column(UUID(as_uuid=True), ForeignKey("calls.id"))
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"))
    model_name = Column(String(255), nullable=False)
    model_type = Column(String(100), nullable=False)
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    latency_ms = Column(Integer, default=0)
    request_payload = Column(JSONB)
    response_payload = Column(JSONB)
    success = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
