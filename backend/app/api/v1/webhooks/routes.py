from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from uuid import UUID
from app.db.session import get_db
from app.models.company_webhook import CompanyWebhook
from app.schemas.auth_schema import ResponseBase

router = APIRouter(prefix="/webhooks", tags=["Webhooks"])

@router.post("/{company_id}", response_model=ResponseBase)
def create_webhook(
    company_id: UUID,
    payload: dict,
    db: Session = Depends(get_db)
):
    """POST /api/v1/webhooks/{company_id}"""
    webhook = CompanyWebhook(
        company_id=company_id,
        webhook_name=payload.get("webhook_name"),
        webhook_url=str(payload.get("webhook_url")),
        event_type=payload.get("event_type"),
        secret_key=payload.get("secret_key"),
        is_active=True
    )

    db.add(webhook)
    db.commit()

    return {
        "success": True,
        "message": "Webhook created successfully"
    }
