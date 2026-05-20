import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base

# app/models/active_call.py

class ActiveCall(Base):
    __tablename__ = "active_calls"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    call_id = Column(UUID(as_uuid=True), ForeignKey("calls.id"), nullable=False)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id"), nullable=False)
    current_node_id = Column(UUID(as_uuid=True), ForeignKey("call_flow_nodes.id"))
    current_status = Column(String(50), default="initiated")
    ai_confidence_score = Column(Float, default=0.0)
    sentiment = Column(String(50), default="neutral")
    escalation_required = Column(Boolean, default=False)
    assigned_human_agent_id = Column(UUID(as_uuid=True), ForeignKey("human_agents.id"))
    started_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
