# Daily Report Model

from sqlalchemy import Column, String, DateTime, ForeignKey, Integer, Float, JSON
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base
import uuid
from datetime import datetime


class DailyReport(Base):
    __tablename__ = "daily_reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)

    # Report Date
    report_date = Column(DateTime, nullable=False)

    # Call Statistics
    total_calls = Column(Integer, default=0)
    inbound_calls = Column(Integer, default=0)
    outbound_calls = Column(Integer, default=0)

    # Call Outcomes
    answered_calls = Column(Integer, default=0)
    completed_calls = Column(Integer, default=0)
    failed_calls = Column(Integer, default=0)
    busy_calls = Column(Integer, default=0)
    no_answer_calls = Column(Integer, default=0)

    # Talk Time
    total_talk_time_seconds = Column(Float, default=0)
    average_call_duration = Column(Float, default=0)

    # Lead Generation
    leads_generated = Column(Integer, default=0)
    leads_qualified = Column(Integer, default=0)
    leads_converted = Column(Integer, default=0)
    leads_rejected = Column(Integer, default=0)

    # AI Performance
    ai_confidence_avg = Column(Float, nullable=True)
    ai_sentiment_avg = Column(Float, nullable=True)
    conversion_rate = Column(Float, default=0)  # Percentage

    # Rejection Analysis
    rejection_reasons = Column(JSON, nullable=True)  # Breakdown of rejection reasons

    created_at = Column(DateTime, default=datetime.utcnow)</content>
<parameter name="filePath">c:\Users\Asus\Downloads\Ai Bpo Assisatant\backend\app\models\daily_report.py