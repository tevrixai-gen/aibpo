# services/company_audit_service.py
#
# FIX 7 — Dedicated Company Audit Service
# -----------------------------------------
# Records every mutation to company data with old/new diff.
# Used by:
#   • Company API (profile, settings, logo, languages, working-hours)
#   • Subscription service (plan changes)
#   • Admin operations (forced overrides)

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.company_audit_log import CompanyAuditLog


class CompanyAuditService:
    """
    Thin service around CompanyAuditLog.
    All writes are synchronous (same DB session as the main request)
    so they participate in the same transaction — zero orphan logs.
    """

    # ──────────────────────────────────────────────────────────────────────────
    # Core write
    # ──────────────────────────────────────────────────────────────────────────

    @staticmethod
    def log(
        db: Session,
        company_id: UUID,
        resource_type: str,
        action: str,
        old_value: Optional[Dict[str, Any]] = None,
        new_value: Optional[Dict[str, Any]] = None,
        performed_by: Optional[UUID] = None,
        description: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> CompanyAuditLog:
        """
        Write a single audit record.

        Parameters
        ----------
        resource_type  : "profile" | "settings" | "logo" | "working_hours"
                         "languages" | "voice_settings" | "subscription" | "plan"
        action         : "create" | "update" | "delete" | "logo_upload" | "plan_change"
        old_value      : dict snapshot BEFORE the change (None for creates)
        new_value      : dict snapshot AFTER the change  (None for deletes)
        performed_by   : user UUID (None = SYSTEM / background job)
        """
        entry = CompanyAuditLog(
            company_id=company_id,
            performed_by=performed_by,
            resource_type=resource_type,
            action=action,
            old_value=old_value,
            new_value=new_value,
            description=description,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        db.add(entry)
        # Flush (not commit) — caller owns the transaction boundary
        db.flush()
        return entry

    # ──────────────────────────────────────────────────────────────────────────
    # Convenience wrappers — called from the Company API
    # ──────────────────────────────────────────────────────────────────────────

    @staticmethod
    def log_profile_update(
        db: Session,
        company_id: UUID,
        old_snapshot: Dict[str, Any],
        new_snapshot: Dict[str, Any],
        performed_by: Optional[UUID] = None,
        ip_address: Optional[str] = None,
    ) -> None:
        CompanyAuditService.log(
            db=db,
            company_id=company_id,
            resource_type="profile",
            action="update",
            old_value=_safe_serialize(old_snapshot),
            new_value=_safe_serialize(new_snapshot),
            performed_by=performed_by,
            description="Company profile updated",
            ip_address=ip_address,
        )

    @staticmethod
    def log_settings_update(
        db: Session,
        company_id: UUID,
        old_snapshot: Dict[str, Any],
        new_snapshot: Dict[str, Any],
        performed_by: Optional[UUID] = None,
        ip_address: Optional[str] = None,
    ) -> None:
        CompanyAuditService.log(
            db=db,
            company_id=company_id,
            resource_type="settings",
            action="update",
            old_value=_safe_serialize(old_snapshot),
            new_value=_safe_serialize(new_snapshot),
            performed_by=performed_by,
            description="Company settings updated",
            ip_address=ip_address,
        )

    @staticmethod
    def log_logo_upload(
        db: Session,
        company_id: UUID,
        old_object_key: Optional[str],
        new_object_key: str,
        new_file_url: str,
        performed_by: Optional[UUID] = None,
        ip_address: Optional[str] = None,
    ) -> None:
        CompanyAuditService.log(
            db=db,
            company_id=company_id,
            resource_type="logo",
            action="logo_upload",
            old_value={"object_key": old_object_key} if old_object_key else None,
            new_value={"object_key": new_object_key, "file_url": new_file_url},
            performed_by=performed_by,
            description="Company logo updated",
            ip_address=ip_address,
        )

    @staticmethod
    def log_plan_change(
        db: Session,
        company_id: UUID,
        old_plan: Optional[str],
        new_plan: str,
        performed_by: Optional[UUID] = None,
        ip_address: Optional[str] = None,
    ) -> None:
        CompanyAuditService.log(
            db=db,
            company_id=company_id,
            resource_type="subscription",
            action="plan_change",
            old_value={"plan": old_plan},
            new_value={"plan": new_plan},
            performed_by=performed_by,
            description=f"Subscription plan changed from {old_plan} → {new_plan}",
            ip_address=ip_address,
        )

    @staticmethod
    def log_working_hours_update(
        db: Session,
        company_id: UUID,
        performed_by: Optional[UUID] = None,
        ip_address: Optional[str] = None,
    ) -> None:
        CompanyAuditService.log(
            db=db,
            company_id=company_id,
            resource_type="working_hours",
            action="update",
            performed_by=performed_by,
            description="Company working hours updated",
            ip_address=ip_address,
        )

    @staticmethod
    def log_languages_update(
        db: Session,
        company_id: UUID,
        performed_by: Optional[UUID] = None,
        ip_address: Optional[str] = None,
    ) -> None:
        CompanyAuditService.log(
            db=db,
            company_id=company_id,
            resource_type="languages",
            action="update",
            performed_by=performed_by,
            description="Company supported languages updated",
            ip_address=ip_address,
        )

    # ──────────────────────────────────────────────────────────────────────────
    # Reads — paginated audit log retrieval
    # ──────────────────────────────────────────────────────────────────────────

    @staticmethod
    def get_audit_logs(
        db: Session,
        company_id: UUID,
        resource_type: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> List[Dict[str, Any]]:
        """
        Paginated company audit log retrieval.
        Optionally filter by resource_type (e.g. "profile", "logo").
        """
        query = (
            db.query(CompanyAuditLog)
            .filter(CompanyAuditLog.company_id == company_id)
        )
        if resource_type:
            query = query.filter(CompanyAuditLog.resource_type == resource_type)

        logs = (
            query
            .order_by(CompanyAuditLog.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )

        return [
            {
                "id": str(log.id),
                "resource_type": log.resource_type,
                "action": log.action,
                "old_value": log.old_value,
                "new_value": log.new_value,
                "performed_by": str(log.performed_by) if log.performed_by else "SYSTEM",
                "description": log.description,
                "ip_address": log.ip_address,
                "timestamp": log.created_at.isoformat(),
            }
            for log in logs
        ]


# ──────────────────────────────────────────────────────────────────────────────
# Private helper — safely serialize SQLAlchemy objects / non-JSON types
# ──────────────────────────────────────────────────────────────────────────────

def _safe_serialize(data: Any) -> Optional[Dict]:
    """Convert a dict (possibly containing UUID / Enum values) to JSON-safe dict."""
    if data is None:
        return None
    try:
        return json.loads(json.dumps(data, default=str))
    except (TypeError, ValueError):
        return {}
