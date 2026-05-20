import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base

# app/models/call_flow_edge.py

class CallFlowEdge(Base):
    __tablename__ = "call_flow_edges"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    version_id = Column(UUID(as_uuid=True), ForeignKey("call_flow_versions.id"))
    source_node_id = Column(UUID(as_uuid=True), ForeignKey("call_flow_nodes.id"))
    target_node_id = Column(UUID(as_uuid=True), ForeignKey("call_flow_nodes.id"))
    condition_type = Column(String(100))
    condition_value = Column(String(255))
    priority = Column(Integer, default=1)
