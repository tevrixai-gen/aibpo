import uuid
from sqlalchemy import Column, String, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base


class AgentLanguage(Base):
    __tablename__ = "agent_languages"


    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ai_agent_id = Column(UUID(as_uuid=True), ForeignKey("ai_agents.id"), nullable=False)
    language_code = Column(String(20), nullable=False)
    language_name = Column(String(100), nullable=False)
    is_primary = Column(Boolean, default=False)
