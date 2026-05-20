import uuid
from sqlalchemy import Column, String, ForeignKey, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base


class AIAgentRule(Base):
    __tablename__ = "ai_agent_rules"


    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ai_agent_id = Column(UUID(as_uuid=True), ForeignKey("ai_agents.id"), nullable=False)

    rule_type = Column(String(100), nullable=False)
    rule_value = Column(Text, nullable=False)

    is_active = Column(Boolean, default=True)
