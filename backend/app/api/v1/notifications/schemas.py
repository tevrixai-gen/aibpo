from pydantic import BaseModel, EmailStr
from typing import Optional, List, Any
from uuid import UUID
from datetime import datetime

class ResponseBase(BaseModel):
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None

class EmailNotificationRequest(BaseModel):
    to_email: EmailStr
    subject: str
    body: str

class SmsNotificationRequest(BaseModel):
    to_phone: str
    message: str

class NotificationResponse(BaseModel):
    id: UUID
    title: str
    message: str
    notification_type: str
    is_read: bool
    created_at: datetime
