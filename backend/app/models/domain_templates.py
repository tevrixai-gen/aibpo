import uuid
from sqlalchemy import Column, String, Text, ForeignKey, Integer, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.db.base import Base

class PromptTemplate(Base):
    __tablename__ = "domain_prompt_templates"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    domain_id = Column(String(50), ForeignKey("domains.id"), nullable=False, index=True)
    template_name = Column(String(255), nullable=False)
    prompt_text = Column(Text, nullable=False)
    language_code = Column(String(10), nullable=False, default="en")
    version = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class FAQTemplate(Base):
    __tablename__ = "domain_faq_templates"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    domain_id = Column(String(50), ForeignKey("domains.id"), nullable=False, index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    language_code = Column(String(10), nullable=False, default="en")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class RuleTemplate(Base):
    __tablename__ = "domain_rule_templates"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    domain_id = Column(String(50), ForeignKey("domains.id"), nullable=False, index=True)
    rule_name = Column(String(255), nullable=False)
    rule_value = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ProductTemplate(Base):
    __tablename__ = "domain_product_templates"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    domain_id = Column(String(50), ForeignKey("domains.id"), nullable=False, index=True)
    product_name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class EscalationTemplate(Base):
    __tablename__ = "domain_escalation_templates"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    domain_id = Column(String(50), ForeignKey("domains.id"), nullable=False, index=True)
    escalation_type = Column(String(100), nullable=False)
    target_queue = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
