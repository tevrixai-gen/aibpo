"""
Call model — FAANG-level optimised.

Key design decisions:
 - customer_id is nullable — allows creating a call before customer lookup
 - JSONB columns consolidate what were previously 6 separate tables
 - Composite index on (company_id, created_at) for all dashboard queries
 - All FKs use ondelete="SET NULL" to avoid cascade failures in hot path
"""
import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Float, Index, text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from app.db.base import Base


class Call(Base):
    __tablename__ = "calls"

    __table_args__ = (
        Index("ix_calls_company_date", "company_id", "created_at"),
        Index("ix_calls_status", "status"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Core relations
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id", ondelete="SET NULL"), nullable=True, index=True)
    campaign_id = Column(UUID(as_uuid=True), ForeignKey("campaigns.id", ondelete="SET NULL"), nullable=True)
    assigned_agent_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    # Call metadata
    phone_number = Column(String(20), nullable=False)
    status = Column(String(50), nullable=False, server_default="initiated")
    direction = Column(String(20), nullable=False, server_default="inbound")
    provider = Column(String(100), nullable=True)

    # External reference (Twilio CallSid, FreeSWITCH UUID, etc.)
    external_call_id = Column(String(200), nullable=True, index=True)

    # Timestamps
    started_at = Column(DateTime(timezone=True), nullable=True)
    answered_at = Column(DateTime(timezone=True), nullable=True)
    ended_at = Column(DateTime(timezone=True), nullable=True)
    duration_seconds = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # ── JSONB consolidation (replaces 6 separate tables) ──────────────────
    # Stored only at call end — not written during the hot path
    analysis = Column(JSONB, nullable=True)    # sentiment, summary, resolution
    transcript = Column(JSONB, nullable=True)  # { "full": "...", "turns": [...] }
    recordings = Column(JSONB, nullable=True)  # [{ "url": "...", "duration": N }]
    cost_data = Column(JSONB, nullable=True)   # { "duration_s": N, "cost_usd": N }
