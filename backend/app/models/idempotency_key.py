import uuid
from sqlalchemy import Column, String, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base


class IdempotencyKey(Base):
    __tablename__ = "idempotency_keys"


    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    idempotency_key = Column(String(255), nullable=False, unique=True)

    endpoint = Column(String(255), nullable=False)
    request_hash = Column(String(255), nullable=False)
    response_body = Column(Text, nullable=True)
