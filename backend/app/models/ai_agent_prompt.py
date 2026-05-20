import uuid
from sqlalchemy import Column, String, ForeignKey, Text, Integer, Boolean
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base


class AIAgentPrompt(Base):
    __tablename__ = "ai_agent_prompts"


    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ai_agent_id = Column(UUID(as_uuid=True), ForeignKey("ai_agents.id"), nullable=False)
    prompt_name = Column(String(255), nullable=False)
    prompt_text = Column(Text, nullable=False)

    version = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)
