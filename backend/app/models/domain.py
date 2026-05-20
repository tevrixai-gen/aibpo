# models/domain.py

import uuid
from sqlalchemy import Column, String, Boolean, Text, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class Domain(Base):
    __tablename__ = "domains"

    id = Column(String(50), primary_key=True) # e.g., 'loan', 'insurance'
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    agents = relationship("DomainAgent", back_populates="domain", cascade="all, delete-orphan")
    company_mappings = relationship("CompanyDomain", back_populates="domain")


class DomainAgent(Base):
    __tablename__ = "domain_agents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    domain_id = Column(String(50), ForeignKey("domains.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    version = Column(String(20), default="v1", nullable=False)

    base_prompt = Column(Text, nullable=False)
    default_tone = Column(String(50), nullable=True)
    default_language = Column(String(20), default="en")

    rules = Column(JSONB, nullable=True) # Array of rules
    compliance = Column(JSONB, nullable=True) # Array of compliance guidelines
    products = Column(JSONB, nullable=True) # Array of product identifiers

    is_active = Column(Boolean, default=True, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    domain = relationship("Domain", back_populates="agents")


class CompanyDomain(Base):
    __tablename__ = "company_domains"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    domain_id = Column(String(50), ForeignKey("domains.id"), nullable=False, index=True)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("domain_agents.id"), nullable=False)
    
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    domain = relationship("Domain", back_populates="company_mappings")
    agent = relationship("DomainAgent")
    company = relationship("Company")


class CompanyDomainConfig(Base):
    __tablename__ = "company_domain_configs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    domain_id = Column(String(50), ForeignKey("domains.id"), nullable=False, index=True)

    tone = Column(String(50), nullable=True)
    language = Column(String(20), nullable=True)
    sales_style = Column(String(50), nullable=True)
    compliance_mode = Column(String(50), nullable=True)

    custom_prompt = Column(Text, nullable=True)
    extra_rules = Column(JSONB, nullable=True)

    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    company = relationship("Company")
