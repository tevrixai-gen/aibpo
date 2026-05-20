# models/company_audit_log.py
#
# FIX 7 — Company Audit Log (FAANG Requirement)
# -----------------------------------------------
# Dedicated table separate from the generic ActivityLog.
# Tracks every change to company-level data:
#   profile, settings, logo, working-hours, languages,
#   voice-settings, subscription, plan assignment.
#
# Design:
#   • old_value / new_value stored as JSONB for full diff history
#   • resource_type + resource_id allow per-resource filtering
#   • performed_by is nullable (SYSTEM-level changes allowed)
#   • Indexed on company_id + created_at for fast paginated reads

import uuid
from datetime import datetime

from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base


class CompanyAuditLog(Base):
    __tablename__ = "company_audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Which company this change belongs to
    company_id = Column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
    )

    # Who made the change (nullable — SYSTEM jobs have no user)
    performed_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    # What type of resource was modified
    # e.g. "profile", "settings", "logo", "working_hours",
    #       "languages", "voice_settings", "subscription", "plan"
    resource_type = Column(String(100), nullable=False)

    # The specific action taken
    # e.g. "update", "create", "delete", "logo_upload", "plan_change"
    action = Column(String(100), nullable=False)

    # JSONB snapshot of the state BEFORE the change (null for creates)
    old_value = Column(JSONB, nullable=True)

    # JSONB snapshot of the state AFTER the change (null for deletes)
    new_value = Column(JSONB, nullable=True)

    # Human-readable summary for admin dashboards
    description = Column(Text, nullable=True)

    # Request context
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    __table_args__ = (
        # Primary query path: get all logs for a company, newest first
        Index("idx_company_audit_company_created", "company_id", "created_at"),
        # Filter by resource type for a company
        Index("idx_company_audit_company_resource", "company_id", "resource_type"),
        # Filter by who made the change
        Index("idx_company_audit_performed_by", "performed_by"),
    )
