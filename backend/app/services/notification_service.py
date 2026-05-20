from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from uuid import UUID
import logging
from datetime import datetime

from app.models.notification import Notification

logger = logging.getLogger(__name__)

class NotificationService:
    @staticmethod
    def send_email(db: Session, payload: Any) -> bool:
        # Logic to send email via SMTP/SendGrid
        logger.info(f"Sending email to {payload.to_email}: {payload.subject}")
        # Log to DB
        return True

    @staticmethod
    def send_sms(db: Session, payload: Any) -> bool:
        # Logic to send SMS via Twilio/Msg91
        logger.info(f"Sending SMS to {payload.to_phone}")
        # Log to DB
        return True

    @staticmethod
    def get_notification_history(db: Session, user_id: UUID) -> List[Notification]:
        return db.query(Notification).filter(Notification.user_id == user_id).order_by(Notification.created_at.desc()).all()

    @staticmethod
    def mark_as_read(db: Session, notification_id: UUID):
        db.query(Notification).filter(Notification.id == notification_id).update({"is_read": True})
        db.commit()
