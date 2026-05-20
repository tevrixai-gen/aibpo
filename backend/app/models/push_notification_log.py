import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.db.base import Base


class PushNotificationLog(Base):
    __tablename__ = "push_notification_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    device_token = Column(String(500), nullable=False)
    title = Column(String(255), nullable=False)
    body = Column(Text, nullable=True)
    delivery_status = Column(String(50), nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
