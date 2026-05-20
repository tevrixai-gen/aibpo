from sqlalchemy import Column, String, DateTime, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.db.base import Base


class AdminProfile(Base):
    __tablename__ = "admin_profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)

    designation = Column(String(255), nullable=True)
    department = Column(String(255), nullable=True)
    employee_code = Column(String(100), nullable=True, unique=True)
    can_manage_users = Column(Boolean, default=False)
    can_manage_billing = Column(Boolean, default=False)
    can_manage_campaigns = Column(Boolean, default=False)
    can_manage_calls = Column(Boolean, default=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
