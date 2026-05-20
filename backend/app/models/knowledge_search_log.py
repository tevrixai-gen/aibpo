import uuid
from sqlalchemy import Column, String, ForeignKey, Integer, Float, Text
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base


class KnowledgeSearchLog(Base):
    __tablename__ = "knowledge_search_logs"


    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    ai_agent_id = Column(UUID(as_uuid=True), ForeignKey("ai_agents.id"), nullable=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)

    query = Column(Text, nullable=False)
    namespace = Column(String(255), nullable=False)
    top_k = Column(Integer, default=5)

    latency_ms = Column(Float, default=0)
    result_count = Column(Integer, default=0)
