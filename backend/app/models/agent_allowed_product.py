import uuid
from sqlalchemy import Column, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base


class AgentAllowedProduct(Base):
    __tablename__ = "agent_allowed_products"


    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ai_agent_id = Column(UUID(as_uuid=True), ForeignKey("ai_agents.id"), nullable=False)
    company_product_id = Column(UUID(as_uuid=True), ForeignKey("company_products.id"), nullable=False)
