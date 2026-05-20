import uuid
from sqlalchemy import Column, String, ForeignKey, Integer, DateTime, Boolean, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.db.base import Base

class SipProviderCredential(Base):
    __tablename__ = "sip_provider_credentials"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sip_provider_id = Column(UUID(as_uuid=True), ForeignKey("sip_providers.id"), nullable=False, index=True)
    
    account_sid = Column(String(255), nullable=True)
    auth_token = Column(String(500), nullable=True)
    api_key = Column(String(255), nullable=True)
    api_secret = Column(String(500), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class SipFailoverRule(Base):
    __tablename__ = "sip_failover_rules"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sip_provider_id = Column(UUID(as_uuid=True), ForeignKey("sip_providers.id"), nullable=False, index=True)
    
    secondary_provider_id = Column(UUID(as_uuid=True), nullable=True)
    tertiary_provider_id = Column(UUID(as_uuid=True), nullable=True)
    max_retry_attempts = Column(Integer, default=3)
    retry_delay_seconds = Column(Integer, default=10)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
