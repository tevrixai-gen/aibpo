import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base

# app/models/ai_memory_snapshot.py

class AIMemorySnapshot(Base):
    __tablename__ = "ai_memory_snapshots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    call_id = Column(UUID(as_uuid=True), ForeignKey("calls.id"))
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"))
    memory_key = Column(String(255))
    memory_value = Column(JSONB)
    snapshot_type = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
