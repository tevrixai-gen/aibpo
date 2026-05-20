from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import uuid
from datetime import datetime

from app.db.session import get_db
from app.models.working_hours import WorkingHours, WorkingHourSlot
from app.models.holiday import CompanyHoliday
from app.models.override import WorkingHourOverride
from app.schemas.working_hours import (
    WorkingHoursCreate, WorkingHoursResponse, 
    HolidayCreate, HolidayResponse,
    OverrideCreate, OverrideResponse,
    AvailabilityResponse
)
from app.services.availability_service import is_company_open
from fastapi import Request

router = APIRouter(tags=["Working Hours & Availability"])

def _get_company_id(request: Request):
    return request.state.company_id

@router.post("/working-hours", response_model=WorkingHoursResponse)
def create_working_hours(
    data: WorkingHoursCreate, 
    request: Request,
    db: Session = Depends(get_db)
):
    company_id = _get_company_id(request)

    # Check if schedule for this day already exists
    existing = db.query(WorkingHours).filter_by(
        company_id=company_id, 
        day_of_week=data.day_of_week
    ).first()
    
    if existing:
        db.delete(existing) # Simple replace for now, or could update
        db.flush()

    working = WorkingHours(
        id=uuid.uuid4(),
        company_id=company_id,
        day_of_week=data.day_of_week,
        timezone=data.timezone,
        is_open=data.is_open,
        after_hours_mode=data.after_hours_mode
    )

    db.add(working)
    db.flush()

    for slot in data.slots:
        db.add(WorkingHourSlot(
            working_hour_id=working.id,
            start_time=slot.start_time,
            end_time=slot.end_time
        ))

    db.commit()
    db.refresh(working)
    return working

@router.post("/holidays", response_model=HolidayResponse)
def add_holiday(
    data: HolidayCreate, 
    request: Request,
    db: Session = Depends(get_db)
):
    company_id = _get_company_id(request)
    holiday = CompanyHoliday(
        id=uuid.uuid4(),
        company_id=company_id,
        **data.model_dump()
    )
    db.add(holiday)
    db.commit()
    db.refresh(holiday)
    return holiday

@router.post("/overrides", response_model=OverrideResponse)
def add_override(
    data: OverrideCreate, 
    request: Request,
    db: Session = Depends(get_db)
):
    company_id = _get_company_id(request)
    override = WorkingHourOverride(
        id=uuid.uuid4(),
        company_id=company_id,
        **data.model_dump()
    )
    db.add(override)
    db.commit()
    db.refresh(override)
    return override

@router.get("/availability", response_model=AvailabilityResponse)
def check_my_availability(request: Request, db: Session = Depends(get_db)):
    """
    Check availability for the authenticated company.
    Uses context from Bearer Token or X-Company-Id header.
    """
    company_id = _get_company_id(request)
    return _perform_availability_check(company_id, db)

@router.get("/availability/{company_id}", response_model=AvailabilityResponse)
def check_availability(company_id: uuid.UUID, db: Session = Depends(get_db)):
    """
    Public/Internal check for a specific company ID.
    """
    return _perform_availability_check(company_id, db)

def _perform_availability_check(company_id: uuid.UUID, db: Session):
    now_utc = datetime.utcnow()
    day_of_week = (now_utc.weekday() + 1) % 7

    working = db.query(WorkingHours).filter_by(
        company_id=company_id, 
        day_of_week=day_of_week
    ).first()

    if not working:
        return {
            "is_open": False, 
            "source": "schedule", 
            "reason": "No schedule for today",
            "mode": "voicemail"
        }

    return is_company_open(db, company_id, working)
