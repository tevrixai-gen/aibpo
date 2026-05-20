# services/company_billing_service.py

from uuid import UUID
from typing import Dict, Any
from sqlalchemy.orm import Session

class CompanyBillingService:

    @staticmethod
    def get_subscription_details(db: Session, company_id: UUID) -> Dict[str, Any]:
        """Step 51: Get Detailed Subscription Info."""
        from app.models.company import Company
        company = db.query(Company).filter(Company.id == company_id).first()
        if not company:
            return {}
            
        return {
            "subscription_plan": company.subscription_plan if hasattr(company.subscription_plan, 'value') else str(company.subscription_plan),
            "allowed_concurrent_calls": getattr(company, 'allowed_concurrent_calls', 25),
            "max_agents": getattr(company, 'max_agents', 50),
            "max_sip_numbers": getattr(company, 'max_sip_numbers', 10),
            "max_monthly_minutes": getattr(company, 'max_monthly_minutes', 100000),
            "max_storage_gb": getattr(company, 'max_storage_gb', 500),
            "billing_cycle": "monthly",
            "renewal_date": "2026-05-19"
        }

    @staticmethod
    def get_billing_status(db: Session, company_id: UUID) -> Dict[str, Any]:
        """Step 52: Get Billing Status."""
        return {
            "status": "paid",
            "last_payment_date": "2026-04-10",
            "next_due_date": "2026-05-10",
            "outstanding_amount": 0.0
        }
