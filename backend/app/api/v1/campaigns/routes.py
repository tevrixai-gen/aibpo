from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.auth_schema import ResponseBase
from app.services.campaign_service import CampaignService # Assuming it exists or I'll use repo
from app.repositories.campaign_repository import CampaignRepository

router = APIRouter(prefix="/campaigns", tags=["Campaigns"])

@router.post("", response_model=ResponseBase)
def create_campaign(payload: dict, db: Session = Depends(get_db)):
    """POST /api/v1/campaigns"""
    repository = CampaignRepository(db)
    result = repository.create(payload)
    return {"success": True, "message": "Campaign created successfully", "data": {"id": str(result.id)}}
