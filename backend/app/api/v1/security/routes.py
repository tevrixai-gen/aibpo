from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List

from app.db.session import get_db
from app.services.security_service import SecurityService
from app.schemas.auth_schema import ResponseBase
from app.api.v1.security.schemas import ApiKeyCreate, IpWhitelistCreate, AuditLogResponse

router = APIRouter(prefix="/security", tags=["Security & Compliance"])

@router.post("/api-keys", response_model=ResponseBase)
def create_api_key(company_id: UUID, payload: ApiKeyCreate, db: Session = Depends(get_db)):
    """POST /api/v1/security/api-keys"""
    key = SecurityService.generate_api_key(db, company_id, payload)
    return {"success": True, "data": {"api_key": key.api_key}}

@router.get("/api-keys", response_model=ResponseBase)
def list_api_keys(company_id: UUID, db: Session = Depends(get_db)):
    """GET /api/v1/security/api-keys"""
    data = SecurityService.list_api_keys(db, company_id)
    return {"success": True, "data": data}

@router.post("/ip-whitelist", response_model=ResponseBase)
def add_ip_whitelist(company_id: UUID, payload: IpWhitelistCreate, db: Session = Depends(get_db)):
    """POST /api/v1/security/ip-whitelist"""
    SecurityService.add_ip_to_whitelist(db, company_id, payload)
    return {"success": True, "message": "IP added to whitelist"}

@router.get("/audit-logs", response_model=ResponseBase)
def get_audit_logs(company_id: UUID, db: Session = Depends(get_db)):
    """GET /api/v1/security/audit-logs"""
    data = SecurityService.get_audit_logs(db, company_id)
    return {"success": True, "data": data}

@router.get("/compliance-status", response_model=ResponseBase)
def get_compliance_status(company_id: UUID):
    """GET /api/v1/security/compliance-status"""
    data = SecurityService.get_compliance_status(company_id)
    return {"success": True, "data": data}
