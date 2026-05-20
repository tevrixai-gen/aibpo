from pydantic import BaseModel
from typing import Optional, List, Any
from uuid import UUID

class ResponseBase(BaseModel):
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None

class QueueCreate(BaseModel):
    queue_name: str
    domain_id: UUID
    language_code: Optional[str] = "en"
    priority: int = 1

class DidLookupRequest(BaseModel):
    phone_number: str

class WorkerAssignmentRequest(BaseModel):
    call_session_id: UUID
    company_id: UUID
    domain_id: UUID
    language_code: Optional[str] = "en"
