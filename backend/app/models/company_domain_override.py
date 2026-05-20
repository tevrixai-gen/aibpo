import uuid
from sqlalchemy import Column, ForeignKey, JSON, String
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base


class CompanyDomainOverride(Base):
    __tablename__ = "company_domain_overrides"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False, index=True)
    domain_id = Column(String(50), ForeignKey("domains.id"), nullable=False, index=True)

    custom_prompt = Column(String, nullable=True)
    custom_llm_model = Column(String(100), nullable=True)
    custom_voice_provider = Column(String(100), nullable=True)
    custom_voice_id = Column(String(255), nullable=True)

    custom_rules = Column(JSON, nullable=True)
    custom_products = Column(JSON, nullable=True)
    custom_faqs = Column(JSON, nullable=True)
    
