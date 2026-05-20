import uuid
from sqlalchemy import Column, String, ForeignKey, Integer, Text, Float
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base


class AgentExecutionLog(Base):
    __tablename__ = "agent_execution_logs"


    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    ai_agent_id = Column(UUID(as_uuid=True), ForeignKey("ai_agents.id"), nullable=False)
    conversation_session_id = Column(UUID(as_uuid=True), nullable=True)

    request_text = Column(Text, nullable=False)
    response_text = Column(Text, nullable=True)

    prompt_tokens = Column(Integer, default=0)
    completion_tokens = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)

    latency_ms = Column(Float, default=0)
    model_name = Column(String(100), nullable=True)
    execution_status = Column(String(50), default="success")
