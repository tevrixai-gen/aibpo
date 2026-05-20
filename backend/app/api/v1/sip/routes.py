from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List

from app.db.session import get_db
from app.services.sip_provider_service import SipProviderService
from app.schemas.auth_schema import ResponseBase
from app.api.v1.sip.schemas import (
    SipProviderCreate, SipNumberCreate, SipCredentialsCreate, SipFailoverRuleCreate
)

router = APIRouter(prefix="/sip-providers", tags=["SIP Providers"])

@router.post("", response_model=ResponseBase)
def create_sip_provider(payload: SipProviderCreate, db: Session = Depends(get_db)):
    """POST /api/v1/sip-providers"""
    provider = SipProviderService.create_provider(db, payload)
    return {
        "success": True, 
        "message": "SIP provider created successfully",
        "data": {"id": str(provider.id), "provider_name": provider.provider_name}
    }

@router.post("/{id}/credentials", response_model=ResponseBase)
def save_provider_credentials(id: UUID, payload: SipCredentialsCreate, db: Session = Depends(get_db)):
    """POST /api/v1/sip-providers/{id}/credentials"""
    SipProviderService.save_credentials(db, id, payload)
    return {"success": True, "message": "Provider credentials saved successfully"}

@router.post("/{id}/failover-rules", response_model=ResponseBase)
def configure_failover_rules(id: UUID, payload: SipFailoverRuleCreate, db: Session = Depends(get_db)):
    """POST /api/v1/sip-providers/{id}/failover-rules"""
    SipProviderService.save_failover_rules(db, id, payload)
    return {"success": True, "message": "Failover rule configured successfully"}

# --- Company SIP Numbers context ---

company_sip_router = APIRouter(prefix="/companies/{company_id}/sip-numbers", tags=["Company SIP Numbers"])

@router.post("/{company_id}/sip-numbers", response_model=ResponseBase)
def create_company_sip_number(company_id: UUID, payload: SipNumberCreate, db: Session = Depends(get_db)):
    """POST /api/v1/companies/{company_id}/sip-numbers"""
    SipProviderService.assign_number(db, company_id, payload)
    return {"success": True, "message": "SIP number created successfully"}
