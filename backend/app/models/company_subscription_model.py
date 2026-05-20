# Company Subscription Model (Admin Panel)

from sqlalchemy import Column, String, Boolean, DateTime, Integer, Float, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base
import uuid
from datetime import datetime


class CompanySubscription(Base):
    __tablename__ = "company_subscriptions_admin" # Using a distinct table name if needed, but admin.py seems to expect the standard one. 
    # Actually, looking at admin.py, it uses 'company_subscriptions' in joins sometimes? 
    # No, it uses 'CompanySubscription' class.
    
    __tablename__ = "company_subscriptions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)

    # Plan Details
    plan_name = Column(String(100), nullable=False)
    plan_type = Column(String(50), nullable=False)  # 8_hours, 12_hours, 24_hours, custom

    # Usage Limits
    monthly_call_minutes = Column(Integer, nullable=False)  # Total minutes per month
    concurrent_calls = Column(Integer, default=1)  # Max concurrent calls
    ai_agents_limit = Column(Integer, default=1)  # Max AI agents

    # Pricing
    monthly_price = Column(Float, nullable=False)
    currency = Column(String(3), default="USD")

    # Billing
    billing_cycle = Column(String(20), default="monthly")  # monthly, yearly
    next_billing_date = Column(DateTime, nullable=True)
    auto_renew = Column(Boolean, default=True)

    # Usage Tracking
    used_minutes = Column(Float, default=0)
    used_calls = Column(Integer, default=0)
    current_period_start = Column(DateTime, default=datetime.utcnow)
    current_period_end = Column(DateTime, nullable=True)

    # Status
    status = Column(String(50), default="active")  # active, expired, cancelled, suspended
    activated_at = Column(DateTime, nullable=True)
    expired_at = Column(DateTime, nullable=True)
    cancelled_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
