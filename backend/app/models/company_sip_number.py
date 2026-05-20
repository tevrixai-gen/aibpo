import uuid
from sqlalchemy import Column, String, Boolean, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base


class CompanySipNumber(Base):
    __tablename__ = "company_sip_numbers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False, index=True)
    sip_provider_id = Column(UUID(as_uuid=True), ForeignKey("sip_providers.id"), nullable=False, index=True)

    phone_number = Column(String(30), unique=True, nullable=False, index=True)
    country_code = Column(String(10), nullable=False)
    language_code = Column(String(20), nullable=True)
    campaign_name = Column(String(255), nullable=True)
    call_flow_id = Column(UUID(as_uuid=True), nullable=True)

    routing_priority = Column(Integer, default=1)
    max_concurrent_calls = Column(Integer, default=10)
    calls_per_minute_limit = Column(Integer, default=60)

    is_active = Column(Boolean, default=True, index=True)
