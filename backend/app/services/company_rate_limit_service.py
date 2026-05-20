# services/company_rate_limit_service.py

from uuid import UUID
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.company_rate_limit import CompanyRateLimit

class CompanyRateLimitService:

    @staticmethod
    def get_rate_limits(db: Session, company_id: UUID) -> Dict[str, Any]:
        """
        Step 32: Get Company Rate Limits.
        """
        limits = db.query(CompanyRateLimit).filter(CompanyRateLimit.company_id == company_id).first()
        if not limits:
            # Return defaults
            return {
                "requests_per_minute": 60,
                "requests_per_hour": 3600,
                "calls_per_day": 1000
            }
        
        return {
            "requests_per_minute": limits.requests_per_minute,
            "requests_per_hour": limits.requests_per_hour,
            "calls_per_day": limits.calls_per_day
        }

    @staticmethod
    def update_rate_limits(db: Session, company_id: UUID, payload: Dict[str, Any]) -> bool:
        """
        Step 33: Update Company Rate Limits.
        """
        limits = db.query(CompanyRateLimit).filter(CompanyRateLimit.company_id == company_id).first()
        if not limits:
            limits = CompanyRateLimit(company_id=company_id)
            db.add(limits)
        
        for key, value in payload.items():
            if hasattr(limits, key):
                setattr(limits, key, value)
        
        db.commit()
        return True
