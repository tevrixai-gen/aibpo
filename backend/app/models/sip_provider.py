import uuid
from sqlalchemy import Column, String, Boolean, Integer
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base


class SipProvider(Base):
    __tablename__ = "sip_providers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    provider_name = Column(String(100), unique=True, nullable=False, index=True)
    display_name = Column(String(255), nullable=False)
    region_code = Column(String(50), nullable=True)
    api_base_url = Column(String(500), nullable=True)
    priority_order = Column(Integer, default=1)
    max_concurrent_calls = Column(Integer, default=100)
    is_active = Column(Boolean, default=True, index=True)
