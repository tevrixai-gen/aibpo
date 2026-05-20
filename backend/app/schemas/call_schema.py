# app/schemas/call_schema.py

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CallCreateSchema(BaseModel):
    company_id: int
    customer_id: int
    campaign_id: Optional[int] = None
    assigned_agent_id: Optional[int] = None
    phone_number: str
    status: str
    direction: str
    provider: Optional[str] = None


class CallResponseSchema(BaseModel):
    id: int
    company_id: int
    customer_id: int
    campaign_id: Optional[int] = None
    status: str
    direction: str
    duration_seconds: Optional[float] = None
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None

    class Config:
        from_attributes = True