import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base

# app/models/call_flow_node.py

class CallFlowNode(Base):
    __tablename__ = "call_flow_nodes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    version_id = Column(UUID(as_uuid=True), ForeignKey("call_flow_versions.id"))
    node_key = Column(String(100), nullable=False)
    node_type = Column(String(100), nullable=False)
    title = Column(String(255))
    prompt_template = Column(Text)
    action_type = Column(String(100))
    position_x = Column(Integer)
    position_y = Column(Integer)
    metadata_json = Column(JSONB)
    created_at = Column(DateTime, default=datetime.utcnow)
