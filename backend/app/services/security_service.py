from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from uuid import UUID
import secrets
import logging
from datetime import datetime, timedelta

from app.models.company_api_key import CompanyApiKey
from app.models.ip_whitelist import IpWhitelist
from app.models.activity_log import ActivityLog

logger = logging.getLogger(__name__)

class SecurityService:
    @staticmethod
    def generate_api_key(db: Session, company_id: UUID, payload: Any) -> CompanyApiKey:
        key = f"sk_{secrets.token_urlsafe(32)}"
        api_key = CompanyApiKey(
            company_id=company_id,
            api_key=key,
            key_name=payload.key_name,
            expires_at=datetime.utcnow() + timedelta(days=payload.expires_in_days) if payload.expires_in_days else None
        )
        db.add(api_key)
        db.commit()
        db.refresh(api_key)
        return api_key

    @staticmethod
    def list_api_keys(db: Session, company_id: UUID) -> List[CompanyApiKey]:
        return db.query(CompanyApiKey).filter(CompanyApiKey.company_id == company_id).all()

    @staticmethod
    def add_ip_to_whitelist(db: Session, company_id: UUID, payload: Any) -> IpWhitelist:
        whitelist = IpWhitelist(
            company_id=company_id,
            ip_address=payload.ip_address,
            description=payload.description
        )
        db.add(whitelist)
        db.commit()
        db.refresh(whitelist)
        return whitelist

    @staticmethod
    def get_audit_logs(db: Session, company_id: UUID) -> List[ActivityLog]:
        return db.query(ActivityLog).filter(ActivityLog.company_id == company_id).order_by(ActivityLog.created_at.desc()).limit(100).all()

    @staticmethod
    def get_compliance_status(company_id: UUID) -> Dict[str, Any]:
        return {
            "status": "compliant",
            "last_scan": datetime.utcnow().isoformat(),
            "checklist": {
                "encryption_at_rest": True,
                "encryption_in_transit": True,
                "mfa_enabled": True,
                "audit_logging": True
            }
        }
