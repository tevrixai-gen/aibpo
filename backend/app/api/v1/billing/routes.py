from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List

from app.db.session import get_db
from app.services.billing_service import BillingService
from app.schemas.auth_schema import ResponseBase
from app.api.v1.billing.schemas import PaymentRequest, BillingSummary, UsageSummary

router = APIRouter(prefix="/billing", tags=["Billing"])

@router.post("/payments", response_model=ResponseBase)
def process_payment(company_id: UUID, payload: PaymentRequest, db: Session = Depends(get_db)):
    """POST /api/v1/billing/payments"""
    payment = BillingService.process_payment(db, company_id, payload)
    return {"success": True, "data": {"payment_id": str(payment.id)}}

@router.get("/companies/{id}/summary", response_model=ResponseBase)
def get_billing_summary(id: UUID, db: Session = Depends(get_db)):
    """GET /api/v1/billing/companies/{id}/summary"""
    data = BillingService.get_billing_summary(db, id)
    return {"success": True, "data": data}

@router.get("/companies/{id}/usage", response_model=ResponseBase)
def get_usage_summary(id: UUID, db: Session = Depends(get_db)):
    """GET /api/v1/billing/companies/{id}/usage"""
    data = BillingService.get_usage_summary(db, id)
    return {"success": True, "data": data}
