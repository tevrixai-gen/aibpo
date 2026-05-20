# models/company_kill_switch_log.py

import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class CompanyKillSwitchLog(Base):
    __tablename__ = "company_kill_switch_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)

    action = Column(String(50), nullable=False)
    reason = Column(Text, nullable=True)
    triggered_by = Column(UUID(as_uuid=True), nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)
