# models/kb_version.py

import uuid
import enum
from sqlalchemy import Column, String, ForeignKey, DateTime, Boolean, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base

class KBVersionStatus(str, enum.Enum):
    DRAFT = "draft"
    PROCESSING = "processing"
    TESTING = "testing"
    LIVE = "live"
    ARCHIVED = "archived"
    FAILED = "failed"

class KnowledgeBaseVersion(Base):
    __tablename__ = "kb_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    
    version_name = Column(String(50), nullable=False) # e.g. "v1.0.0"
    status = Column(String(50), default=KBVersionStatus.DRAFT, nullable=False)
    
    # Structured KB Data
    # Phase 1: Pre-Verification Data
    structured_data = Column(JSONB, nullable=True) 
    # Example:
    # {
    #   "industry": "Loans",
    #   "offerings": ["Personal Loan", "Gold Loan"],
    #   "target_audience": "Working professionals",
    #   "eligibility": ["Age > 21", "Salary > 20k"],
    #   "benefits": ["Low interest", "Fast approval"],
    #   "rejection_reasons": ["Low credit score", "Incomplete documents"]
    # }

    # Meta information
    summary = Column(Text, nullable=True)
    change_log = Column(Text, nullable=True)
    
    is_active = Column(Boolean, default=False)
    
    # Validation results
    validation_results = Column(JSONB, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    published_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    company = relationship("Company", backref="kb_versions", foreign_keys=[company_id])
    knowledge_entries = relationship("KnowledgeBase", back_populates="version", cascade="all, delete-orphan")
