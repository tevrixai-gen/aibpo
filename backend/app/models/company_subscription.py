# models/company_subscription.py
#
# Unified Company Subscription Model
# -----------------------------------------
# This model serves both the normalized plan-based architecture 
# and the legacy denormalized admin architecture.

import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean, Column, DateTime, ForeignKey, Index,
    Integer, String, Float
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class CompanySubscription(Base):
    __tablename__ = "company_subscriptions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # ── Normalized Fields ────────────────────────────────────────────────────
    plan_id = Column(
        UUID(as_uuid=True),
        ForeignKey("plans.id", ondelete="RESTRICT"),
        nullable=True, # Nullable for legacy/manual subscriptions
        index=True,
    )
    
    # ── Denormalized Fields (Used by Admin Panel) ────────────────────────────
    plan_name = Column(String(100), nullable=True)
    plan_type = Column(String(50), nullable=True)  # 8_hours, 12_hours, 24_hours, custom
    
    monthly_call_minutes = Column(Integer, nullable=True)
    concurrent_calls = Column(Integer, default=1)
    ai_agents_limit = Column(Integer, default=1)
    
    monthly_price = Column(Float, nullable=True)
    currency = Column(String(3), default="USD")

    # ── Billing & Period ─────────────────────────────────────────────────────
    billing_cycle = Column(String(20), default="monthly", nullable=False)  # monthly | yearly
    auto_renew = Column(Boolean, default=True, nullable=False)

    # Standard period fields
    start_date = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    end_date = Column(DateTime(timezone=True), nullable=True)
    
    # Legacy/Admin period fields (mirrors above)
    activated_at = Column(DateTime(timezone=True), nullable=True)
    expired_at = Column(DateTime(timezone=True), nullable=True)
    next_billing_date = Column(DateTime(timezone=True), nullable=True)

    # ── Runtime usage ────────────────────────────────────────────────────────
    used_minutes = Column(Float, default=0.0, nullable=False)
    used_calls = Column(Integer, default=0, nullable=False)
    used_storage_gb = Column(Float, default=0.0, nullable=False)
    
    current_period_start = Column(DateTime(timezone=True), default=datetime.utcnow)
    current_period_end = Column(DateTime(timezone=True), nullable=True)

    # ── Lifecycle ────────────────────────────────────────────────────────────
    # active | expired | cancelled | suspended | trial
    subscription_status = Column(String(50), default="active", nullable=False)
    status = Column(String(50), default="active") # Legacy alias for admin panel

    cancelled_at = Column(DateTime(timezone=True), nullable=True)
    cancel_reason = Column(String(500), nullable=True)

    # ── Metadata ─────────────────────────────────────────────────────────────
    price_at_activation = Column(Float, nullable=True)
    currency_at_activation = Column(String(3), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    # Relationships
    plan = relationship("Plan", back_populates="subscriptions")

    __table_args__ = (
        Index("idx_company_sub_company_status", "company_id", "subscription_status"),
        Index("idx_company_sub_plan_id", "plan_id"),
        Index("idx_company_sub_end_date", "end_date"),
    )
