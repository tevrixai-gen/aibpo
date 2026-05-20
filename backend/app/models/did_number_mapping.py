import uuid
from sqlalchemy import Column, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base


class DIDNumberMapping(Base):
    __tablename__ = "did_number_mapping"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    phone_number = Column(String(30), unique=True, nullable=False, index=True)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False, index=True)
    domain_id = Column(String(50), ForeignKey("domains.id"), nullable=False, index=True)
    sip_provider_id = Column(UUID(as_uuid=True), ForeignKey("sip_providers.id"), nullable=False)
