from sqlalchemy import Column, String, DateTime, ForeignKey, BigInteger
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from app.db.base import Base


class WebhookRetryLog(Base):
    __tablename__ = "webhook_retry_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    webhook_log_id = Column(UUID(as_uuid=True), ForeignKey("webhook_logs.id"), nullable=False, index=True)
    retry_attempt = Column(BigInteger, nullable=False)
    retry_status = Column(String(50), nullable=False)
    retry_at = Column(DateTime(timezone=True), server_default=func.now())
