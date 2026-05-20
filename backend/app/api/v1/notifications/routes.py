from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List

from app.db.session import get_db
from app.services.notification_service import NotificationService
from app.schemas.auth_schema import ResponseBase
from app.api.v1.notifications.schemas import EmailNotificationRequest, SmsNotificationRequest, NotificationResponse

router = APIRouter(prefix="/notifications", tags=["Notifications"])

@router.post("/email", response_model=ResponseBase)
def send_email_notification(payload: EmailNotificationRequest, db: Session = Depends(get_db)):
    """POST /api/v1/notifications/email"""
    NotificationService.send_email(db, payload)
    return {"success": True, "message": "Email sent successfully"}

@router.post("/sms", response_model=ResponseBase)
def send_sms_notification(payload: SmsNotificationRequest, db: Session = Depends(get_db)):
    """POST /api/v1/notifications/sms"""
    NotificationService.send_sms(db, payload)
    return {"success": True, "message": "SMS sent successfully"}

@router.get("/history", response_model=ResponseBase)
def get_notification_history(user_id: UUID, db: Session = Depends(get_db)):
    """GET /api/v1/notifications/history"""
    data = NotificationService.get_notification_history(db, user_id)
    return {"success": True, "data": data}

@router.put("/{id}/read", response_model=ResponseBase)
def mark_notification_read(id: UUID, db: Session = Depends(get_db)):
    """PUT /api/v1/notifications/{id}/read"""
    NotificationService.mark_as_read(db, id)
    return {"success": True, "message": "Notification marked as read"}
