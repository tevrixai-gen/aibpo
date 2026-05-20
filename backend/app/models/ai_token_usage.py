import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base

# app/models/ai_token_usage.py

class AITokenUsage(Base):
    __tablename__ = "ai_token_usage"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"))
    call_id = Column(UUID(as_uuid=True), ForeignKey("calls.id"))
    model_name = Column(String(255))
    token_type = Column(String(100))
    token_count = Column(Integer, default=0)
    estimated_cost = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
