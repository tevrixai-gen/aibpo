import uuid
from sqlalchemy import Column, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base


class AgentEscalation(Base):
    __tablename__ = "agent_escalations"


    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ai_agent_id = Column(UUID(as_uuid=True), ForeignKey("ai_agents.id"), nullable=False)
    escalation_rule_id = Column(UUID(as_uuid=True), ForeignKey("escalation_rules.id"), nullable=False)
