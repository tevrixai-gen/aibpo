import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON, ARRAY, Time
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base

# app/models/human_agent.py

class HumanAgent(Base):
    __tablename__ = "human_agents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"))
    full_name = Column(String(255), nullable=False)
    email = Column(String(255))
    phone_number = Column(String(50))
    role = Column(String(100))
    skill_tags = Column(ARRAY(String))
    languages = Column(ARRAY(String))
    shift_start = Column(Time)
    shift_end = Column(Time)
    status = Column(String(50), default="offline")
    sip_extension = Column(String(50))
    max_concurrent_calls = Column(Integer, default=3)
