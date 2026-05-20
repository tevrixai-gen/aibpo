from pydantic import BaseModel
from typing import Optional, List, Any
from uuid import UUID
from datetime import datetime

class ResponseBase(BaseModel):
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None

class ApiKeyCreate(BaseModel):
    key_name: str
    expires_in_days: Optional[int] = 365

class IpWhitelistCreate(BaseModel):
    ip_address: str
    description: Optional[str] = None

class AuditLogResponse(BaseModel):
    id: UUID
    activity_type: str
    description: Optional[str]
    ip_address: Optional[str]
    created_at: datetime
