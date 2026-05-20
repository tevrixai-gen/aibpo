# Company Profile Model

from sqlalchemy import Column, String, Boolean, DateTime, Text, JSON, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base
import uuid
from datetime import datetime


class CompanyProfile(Base):
    __tablename__ = "company_profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)

    # Basic Info
    company_name = Column(String(255), nullable=False)
    address = Column(Text, nullable=True)
    about = Column(Text, nullable=True)
    sector = Column(String(100), nullable=False)  # loans, credit, edutech, others

    # Contact Info
    website = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    email = Column(String(255), nullable=True)

    # Business Rules & Regulations
    rules_regulations = Column(JSON, nullable=True)  # Store as JSON
    offers = Column(JSON, nullable=True)  # Available offers
    plans = Column(JSON, nullable=True)  # Subscription plans

    # AI Configuration
    ai_personality = Column(JSON, nullable=True)  # AI behavior settings
    call_scripts = Column(JSON, nullable=True)  # Custom call scripts

    # Status
    is_profile_complete = Column(Boolean, default=False)
    setup_completed_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)