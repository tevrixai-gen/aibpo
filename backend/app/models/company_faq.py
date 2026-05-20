import uuid
from sqlalchemy import Column, String, ForeignKey, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base


class CompanyFAQ(Base):
    __tablename__ = "company_faqs"


    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False, index=True)

    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)

    category = Column(String(100), nullable=True)
    language = Column(String(20), default="en")

    is_active = Column(Boolean, default=True)
