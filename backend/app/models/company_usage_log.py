# models/company_usage_log.py

import uuid
from datetime import datetime

from sqlalchemy import Column, Integer, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class CompanyUsageLog(Base):
    __tablename__ = "company_usage_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)

    total_calls = Column(Integer, default=0)
    total_minutes = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)
    active_calls = Column(Integer, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)
