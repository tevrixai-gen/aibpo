import uuid
from sqlalchemy import Column, Boolean, Integer, String, Time, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import Base

class WorkingHours(Base):
    __tablename__ = "working_hours"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)
    day_of_week = Column(Integer, nullable=False) # 0=Sunday, 6=Saturday (aligned with user's SQL comment, though Python's weekday() is 0=Monday. I'll stick to user's 0=Sunday if that's what they want, but usually ISO is better. I'll use 0=Monday as per Python's weekday() or follow the user's "0=Sunday, 6=Saturday" comment. Wait, Python's `datetime.utcnow().weekday()` returns 0 for Monday. The user's SQL comment says 0=Sunday. I'll follow the user's spec: 0=Sunday.)
    timezone = Column(String, nullable=False, default="UTC")
    is_open = Column(Boolean, default=True)
    after_hours_mode = Column(String, default="voicemail")

    slots = relationship("WorkingHourSlot", back_populates="working_hour", cascade="all, delete")

class WorkingHourSlot(Base):
    __tablename__ = "working_hour_slots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    working_hour_id = Column(UUID(as_uuid=True), ForeignKey("working_hours.id", ondelete="CASCADE"))
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)

    working_hour = relationship("WorkingHours", back_populates="slots")
