import uuid
from sqlalchemy import Column, String, Text, ForeignKey, Float, Integer, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from app.db.base import Base

class AiAgentVersion(Base):
    __tablename__ = "ai_agent_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("ai_agents.id", ondelete="CASCADE"), nullable=False, index=True)
    
    version_name = Column(String(50), nullable=False, default="v1")
    system_prompt = Column(Text, nullable=False)
    
    model = Column(String(100), nullable=False, default="gpt-4o-mini")
    temperature = Column(Float, default=0.7)
    max_tokens = Column(Integer, default=1000)
    
    status = Column(String(20), default="published") # draft, published, archived
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
