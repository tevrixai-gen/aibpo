import uuid
from sqlalchemy import Column, String, ForeignKey, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base


class ComplianceRule(Base):
    __tablename__ = "compliance_rules"


    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False, index=True)

    rule_name = Column(String(255), nullable=False)
    rule_type = Column(String(100), nullable=False)
    rule_text = Column(Text, nullable=False)

    severity = Column(String(50), default="medium")
    is_active = Column(Boolean, default=True)
