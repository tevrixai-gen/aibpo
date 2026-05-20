import uuid
from sqlalchemy import Column, String, ForeignKey, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base


class CompanyProduct(Base):
    __tablename__ = "company_products"


    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False, index=True)

    product_name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    product_code = Column(String(100), nullable=True)

    category = Column(String(100), nullable=True)
    pricing_document_url = Column(Text, nullable=True)

    is_active = Column(Boolean, default=True)
