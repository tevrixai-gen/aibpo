# models/company_webhook.py

import uuid
from datetime import datetime

from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class CompanyWebhook(Base):
    __tablename__ = "company_webhooks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)

    webhook_name = Column(String(100), nullable=False)
    webhook_url = Column(Text, nullable=False)
    secret_key = Column(String(255), nullable=True)

    event_type = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime, default=datetime.utcnow)
