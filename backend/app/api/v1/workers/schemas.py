from pydantic import BaseModel
from typing import Optional, List, Any
from uuid import UUID

class ResponseBase(BaseModel):
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None

class WorkerCreate(BaseModel):
    worker_name: str
    worker_type: str = "voice_ai"
    region: Optional[str] = "india-south"

class WorkerResponse(BaseModel):
    id: UUID
    worker_name: str
    worker_type: str
    region: Optional[str]

class WorkerHealth(BaseModel):
    status: str
    cpu_usage: int
    memory_usage: int

class WorkerCapacity(BaseModel):
    max_capacity: int
    active_calls: int
    available_slots: int
