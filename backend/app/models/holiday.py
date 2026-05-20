import uuid
from sqlalchemy import Column, Date, String, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base

class CompanyHoliday(Base):
    __tablename__ = "company_holidays"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)
    holiday_date = Column(Date, nullable=False)
    name = Column(String)
    is_closed = Column(Boolean, default=True)
