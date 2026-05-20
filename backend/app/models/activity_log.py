import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=True, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)

    activity_type = Column(String(100), nullable=False, index=True) # e.g., 'API_ACCESS', 'SETTINGS_UPDATE', 'SECURITY_EVENT'
    activity_source = Column(String(100), nullable=True, index=True) # e.g., 'USER', 'AGENT', 'SYSTEM'
    description = Column(Text, nullable=True)
    
    # Flexible metadata for audit trails (replacing old_value/new_value from audit logs)
    metadata_json = Column(JSONB, nullable=True) # PostgreSQL JSONB for performance
    
    # Request/Context details
    path = Column(String(500), nullable=True)
    method = Column(String(10), nullable=True)
    status_code = Column(Integer, nullable=True)
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, index=True)
