# models/plan.py
#
# FIX 8 — Centralized Plans Master Table  (FAANG Fix)
# -----------------------------------------------------
# Before : Plan details were duplicated per company in company_subscriptions
# After  : Single plans_master table; company_subscriptions references plan_id
#
# Benefits:
#   • Update pricing in ONE place — all companies see it instantly
#   • Add/remove features without schema migrations
#   • Prevents price duplication / inconsistency across tenants
#
# Relationship:
#   Plan ────< PlanFeature       (one plan has many feature rows)
#   Plan ────< CompanySubscription (one plan has many active subscribers)

import uuid
from sqlalchemy import (
    Boolean, Column, DateTime, Float, Integer,
    String, Text, UniqueConstraint, Index
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class Plan(Base):
    __tablename__ = "plans"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Human-readable name shown to customers
    name = Column(String(100), nullable=False)

    # URL-safe identifier used in code & API (e.g. "pro", "enterprise")
    slug = Column(String(100), nullable=False, unique=True, index=True)

    # Short marketing description
    description = Column(Text, nullable=True)

    # ── Pricing ─────────────────────────────────────────────────────────────
    monthly_price = Column(Float, nullable=False)
    yearly_price = Column(Float, nullable=True)    # nullable → same as monthly × 12 if absent
    currency = Column(String(3), default="USD", nullable=False)

    # ── Hard limits (replaces duplicated columns in company_subscriptions) ──
    max_users = Column(Integer, nullable=True)           # None = unlimited
    max_calls_per_day = Column(Integer, nullable=True)
    max_campaigns = Column(Integer, nullable=True)
    max_storage_gb = Column(Integer, nullable=True)
    max_monthly_minutes = Column(Integer, nullable=True)
    max_concurrent_calls = Column(Integer, nullable=True)
    max_agents = Column(Integer, nullable=True)
    max_sip_numbers = Column(Integer, nullable=True)

    # ── Feature flags ────────────────────────────────────────────────────────
    allow_premium_models = Column(Boolean, default=False, nullable=False)
    allow_custom_voice = Column(Boolean, default=False, nullable=False)
    allow_multi_language = Column(Boolean, default=False, nullable=False)
    allow_priority_support = Column(Boolean, default=False, nullable=False)
    allow_analytics_export = Column(Boolean, default=False, nullable=False)
    allow_custom_domain = Column(Boolean, default=False, nullable=False)
    allow_white_label = Column(Boolean, default=False, nullable=False)

    # ── Lifecycle ────────────────────────────────────────────────────────────
    is_active = Column(Boolean, default=True, nullable=False)
    is_public = Column(Boolean, default=True, nullable=False)   # False = hidden/enterprise-only
    display_order = Column(Integer, default=0, nullable=False)  # for pricing-page ordering

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    # Relationships
    features = relationship("PlanFeature", back_populates="plan", cascade="all, delete-orphan")
    subscriptions = relationship("CompanySubscription", back_populates="plan")

    __table_args__ = (
        Index("idx_plans_slug_active", "slug", "is_active"),
        Index("idx_plans_public_order", "is_public", "display_order"),
    )
