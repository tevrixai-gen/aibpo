# AI Call Log Model

from sqlalchemy import Column, String, Boolean, DateTime, Text, Float, JSON, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base
import uuid
from datetime import datetime


class AICallLog(Base):
    __tablename__ = "ai_call_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("company_customers.id", ondelete="CASCADE"), nullable=False)

    # Call Details
    call_sid = Column(String(255), nullable=True)  # Twilio call SID
    direction = Column(String(20), nullable=False)  # inbound, outbound
    phone_number = Column(String(20), nullable=False)

    # Call Status
    status = Column(String(50), nullable=False)  # initiated, ringing, answered, completed, failed, busy, no_answer
    duration_seconds = Column(Float, default=0)
    talk_time_seconds = Column(Float, default=0)

    # AI Performance
    ai_agent_id = Column(UUID(as_uuid=True), nullable=True)
    ai_confidence_score = Column(Float, nullable=True)  # 0-1
    ai_sentiment_score = Column(Float, nullable=True)  # -1 to 1

    # Customer Response
    customer_interest_level = Column(String(50), nullable=True)  # high, medium, low, none
    customer_response = Column(Text, nullable=True)  # What customer said
    follow_up_required = Column(Boolean, default=False)
    follow_up_date = Column(DateTime, nullable=True)

    # Lead Status
    lead_status = Column(String(50), default="contacted")  # contacted, interested, qualified, converted, rejected
    conversion_probability = Column(Float, nullable=True)  # 0-1

    # Rejection Analysis
    rejection_reason = Column(String(255), nullable=True)
    rejection_category = Column(String(100), nullable=True)  # price, timing, competition, not_interested, etc.
    rejection_details = Column(Text, nullable=True)

    # Document Status
    documents_required = Column(JSON, nullable=True)  # List of required documents
    documents_uploaded = Column(JSON, nullable=True)  # Uploaded documents status
    documents_verified = Column(Boolean, default=False)
    verification_notes = Column(Text, nullable=True)

    # Call Metadata
    call_recording_url = Column(Text, nullable=True)
    transcript = Column(Text, nullable=True)
    ai_notes = Column(Text, nullable=True)

    # Timestamps
    started_at = Column(DateTime, nullable=True)
    answered_at = Column(DateTime, nullable=True)
    ended_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
