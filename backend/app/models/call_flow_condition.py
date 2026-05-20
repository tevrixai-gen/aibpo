import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base

# app/models/call_flow_condition.py

class CallFlowCondition(Base):
    __tablename__ = "call_flow_conditions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    edge_id = Column(UUID(as_uuid=True), ForeignKey("call_flow_edges.id"))
    field_name = Column(String(100))
    operator = Column(String(50))
    comparison_value = Column(String(255))
    logical_operator = Column(String(10), default="AND")
    
