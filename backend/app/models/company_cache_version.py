# models/company_cache_version.py

import uuid
from datetime import datetime

from sqlalchemy import Column, Integer, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class CompanyCacheVersion(Base):
    __tablename__ = "company_cache_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)

    profile_version = Column(Integer, default=1)
    settings_version = Column(Integer, default=1)
    voice_version = Column(Integer, default=1)
    language_version = Column(Integer, default=1)
    working_hours_version = Column(Integer, default=1)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
