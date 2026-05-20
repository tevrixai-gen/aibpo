# models/company_health_status.py

import uuid
from datetime import datetime

from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class CompanyHealthStatus(Base):
    __tablename__ = "company_health_status"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)

    redis_status = Column(String(20), default="healthy")
    postgres_status = Column(String(20), default="healthy")
    sip_status = Column(String(20), default="healthy")
    llm_status = Column(String(20), default="healthy")
    stt_status = Column(String(20), default="healthy")
    tts_status = Column(String(20), default="healthy")

    active_calls = Column(Integer, default=0)
    failed_calls = Column(Integer, default=0)
    queue_depth = Column(Integer, default=0)

    is_system_healthy = Column(Boolean, default=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
