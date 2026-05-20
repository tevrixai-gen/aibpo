# app/services/audit_service.py

from uuid import UUID
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.models.activity_log import ActivityLog


from app.redis.redis_client import redis_client
import json

class AuditService:
    @staticmethod
    async def log_audit(event: dict):
        await redis_client.rpush("audit_logs", json.dumps(event))

    @staticmethod
    def create_audit_log(db: Session, payload: dict):
        audit_log = ActivityLog(**payload)
        db.add(audit_log)
        db.commit()
        db.refresh(audit_log)
        return audit_log

    @staticmethod
    def get_company_audit_logs(db: Session, company_id: UUID, page: int = 1, page_size: int = 10) -> List[Dict[str, Any]]:
        """
        Step 17: Get Company Audit Logs.
        Maps ActivityLog to the requested audit log format.
        """
        logs = db.query(ActivityLog).filter(ActivityLog.company_id == company_id)\
                 .order_by(ActivityLog.created_at.desc())\
                 .offset((page - 1) * page_size).limit(page_size).all()
        
        return [
            {
                "action": log.activity_type,
                "performed_by": str(log.user_id) if log.user_id else "SYSTEM",
                "old_value": log.metadata_json.get("old_value") if log.metadata_json else None,
                "new_value": log.metadata_json.get("new_value") if log.metadata_json else None,
                "timestamp": log.created_at
            }
            for log in logs
        ]