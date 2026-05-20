from pydantic import BaseModel
from typing import List, Optional
from datetime import time, datetime, date
from uuid import UUID

class SlotSchema(BaseModel):
    start_time: time
    end_time: time

    class Config:
        from_attributes = True

class WorkingHoursCreate(BaseModel):
    day_of_week: int
    timezone: str
    is_open: bool = True
    after_hours_mode: str = "voicemail"
    slots: List[SlotSchema]

class WorkingHoursResponse(BaseModel):
    id: UUID
    company_id: UUID
    day_of_week: int
    timezone: str
    is_open: bool
    after_hours_mode: str
    slots: List[SlotSchema]

    class Config:
        from_attributes = True

class HolidayCreate(BaseModel):
    holiday_date: date
    name: str
    is_closed: bool = True

class HolidayResponse(BaseModel):
    id: UUID
    company_id: UUID
    holiday_date: date
    name: str
    is_closed: bool

    class Config:
        from_attributes = True

class OverrideCreate(BaseModel):
    start_datetime: datetime
    end_datetime: datetime
    is_open: bool
    reason: Optional[str] = None

class OverrideResponse(BaseModel):
    id: UUID
    company_id: UUID
    start_datetime: datetime
    end_datetime: datetime
    is_open: bool
    reason: Optional[str]

    class Config:
        from_attributes = True

class AvailabilityResponse(BaseModel):
    is_open: bool
    source: str # 'schedule', 'holiday', 'override'
    reason: Optional[str] = None
    mode: Optional[str] = None # 'voicemail', 'bot', etc.
