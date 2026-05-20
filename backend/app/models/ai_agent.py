import uuid
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class AiAgent(Base):
    __tablename__ = "ai_agents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)
    domain_id = Column(String(50), ForeignKey("domains.id"), nullable=True)

    name = Column(String(255), nullable=False)
    goal = Column(Text, nullable=True)
    
    system_prompt = Column(Text, nullable=False)
    tone = Column(String(100), nullable=True)
    
    rules = Column(JSONB, nullable=True) # List of strings
    tools = Column(JSONB, nullable=True) # List of tool names
    
    active_version_id = Column(UUID(as_uuid=True), nullable=True)
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    company = relationship("Company")
    domain = relationship("Domain")
