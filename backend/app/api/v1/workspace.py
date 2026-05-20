from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from typing import List, Optional, Any
from uuid import UUID
from datetime import datetime

from app.db.session import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.company import Company, CompanySettings
from app.models.domain import Domain, CompanyDomain
from app.models.kb_version import KnowledgeBaseVersion, KBVersionStatus
from app.services.company_service import CompanyService
from app.services.company_cache_service import CompanyCacheService
from app.core.redis import redis_client

router = APIRouter(prefix="/workspace", tags=["Workspace"])

@router.get("/status")
def get_workspace_status(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    FAANG: Returns the current workspace readiness and activation progress.
    """
    company_id = current_user.company_id
    company = db.query(Company).filter(Company.id == company_id).first()
    
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    # Dynamic readiness calculation
    steps = {
        "identity": bool(company.company_name and company.company_logo_object_key),
        "domain": bool(db.query(CompanyDomain).filter_by(company_id=company_id).first()),
        "knowledge": bool(db.query(KnowledgeBaseVersion).filter_by(company_id=company_id, status=KBVersionStatus.LIVE).first()),
        "compliance": bool(company.settings and company.settings.enable_call_recording), # Example check
        "voice": bool(company.voice_settings and company.voice_settings.voice_id),
        "sandbox": company.activation_progress.get("sandbox_tested", False),
        "deployment": company.workspace_status == "live"
    }
    
    completed_count = sum(1 for v in steps.values() if v)
    readiness_score = int((completed_count / len(steps)) * 100)
    
    # Update DB if changed
    if company.readiness_score != readiness_score:
        company.readiness_score = readiness_score
        db.commit()

    return {
        "readiness_score": readiness_score,
        "status": company.workspace_status,
        "steps": steps,
        "estimated_go_live": "2 hours" if readiness_score < 100 else "Live"
    }

@router.post("/activate-step/{step}")
def mark_step_completed(
    step: str,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Manually mark an activation step as completed (useful for sandbox/deployment flow).
    """
    company = db.query(Company).filter(Company.id == current_user.company_id).first()
    progress = dict(company.activation_progress or {})
    progress[f"{step}_completed"] = True
    progress[f"{step}_at"] = datetime.utcnow().isoformat()
    
    company.activation_progress = progress
    db.commit()
    
    return {"success": True, "progress": progress}

@router.post("/deploy")
def deploy_workspace(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Final deployment step. Moves workspace from 'ready' to 'live'.
    """
    company = db.query(Company).filter(Company.id == current_user.company_id).first()
    
    if company.readiness_score < 80:
        raise HTTPException(
            status_code=400, 
            detail=f"Readiness score too low ({company.readiness_score}%). Minimum 80% required for production deployment."
        )
        
    company.workspace_status = "live"
    company.onboarding_completed = True
    db.commit()
    
    # Invalidate caches
    CompanyCacheService.invalidate_company_cache(redis_client, company.id)
    
    return {"success": True, "status": "live", "message": "AI Workspace deployed to production!"}
