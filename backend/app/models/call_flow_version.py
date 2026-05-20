import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base

# app/models/call_flow_version.py

class CallFlowVersion(Base):
    __tablename__ = "call_flow_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    call_flow_id = Column(UUID(as_uuid=True), ForeignKey("call_flows.id"), nullable=False)
    version_number = Column(Integer, nullable=False)
    status = Column(String(50), default="draft")
    published_at = Column(DateTime)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
