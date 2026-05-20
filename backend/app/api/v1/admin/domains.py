# api/v1/admin/domains.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.domain import Domain, DomainAgent
from app.schemas.domain_schema import DomainCreate, DomainAgentCreate, DomainResponse, DomainAgentResponse
from app.core.security import get_current_active_user
from app.models.user import User

router = APIRouter(prefix="/admin/domains", tags=["Admin - Domains"])

@router.post("", response_model=dict)
def create_domain(
    payload: DomainCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # FAANG Check: Only super-admins should create master domains
    # if not current_user.is_super_admin: raise HTTPException(403)
    
    existing = db.query(Domain).filter_by(id=payload.id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Domain already exists")
        
    domain = Domain(**payload.dict())
    db.add(domain)
    db.commit()
    return {"success": True, "data": {"id": domain.id, "created": True}}

@router.post("/agents", response_model=dict)
def create_domain_agent(
    payload: DomainAgentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    domain = db.query(Domain).filter_by(id=payload.domain_id).first()
    if not domain:
        raise HTTPException(status_code=404, detail="Domain not found")
        
    agent = DomainAgent(**payload.dict())
    db.add(agent)
    db.commit()
    return {"success": True, "data": {"agent_id": str(agent.id), "domain_id": agent.domain_id}}
