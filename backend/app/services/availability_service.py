from datetime import datetime
import pytz
import json
from redis import Redis
from app.core.config import settings
from app.models.holiday import CompanyHoliday
from app.models.override import WorkingHourOverride
from app.services.working_hours_service import is_open_now

def is_company_open(db, company_id, working_hours):
    """
    Decision engine for company availability.
    Priority: Override > Holiday > Working Hours (Base)
    """
    if not working_hours:
        return {
            "is_open": False,
            "source": "schedule",
            "reason": "No schedule defined",
            "mode": "voicemail"
        }

    tz = pytz.timezone(working_hours.timezone)
    now = datetime.now(tz)

    # 1. CHECK OVERRIDE (REAL-TIME CONTROL)
    override = db.query(WorkingHourOverride).filter(
        WorkingHourOverride.company_id == company_id,
        WorkingHourOverride.start_datetime <= now.replace(tzinfo=None), # DB stores naive UTC
        WorkingHourOverride.end_datetime >= now.replace(tzinfo=None)
    ).first()

    if override:
        return {
            "is_open": override.is_open,
            "source": "override",
            "reason": override.reason,
            "mode": working_hours.after_hours_mode if not override.is_open else None
        }

    # 2. CHECK HOLIDAY
    today = now.date()
    holiday = db.query(CompanyHoliday).filter_by(
        company_id=company_id, 
        holiday_date=today
    ).first()

    if holiday and holiday.is_closed:
        return {
            "is_open": False,
            "source": "holiday",
            "reason": holiday.name,
            "mode": working_hours.after_hours_mode
        }

    # 3. CHECK WORKING HOURS
    open_status = is_open_now(working_hours, now)
    
    result = {
        "is_open": open_status,
        "source": "schedule",
        "reason": None,
        "mode": working_hours.after_hours_mode if not open_status else None
    }

    # CACHE RESULT (Short TTL for schedule checks)
    try:
        redis_client = Redis(
            host=settings.REDIS_HOST, 
            port=settings.REDIS_PORT, 
            db=settings.REDIS_DB, 
            password=settings.REDIS_PASSWORD,
            decode_responses=True
        )
        cache_key = f"availability:{company_id}:{now.date()}"
        redis_client.set(cache_key, json.dumps(result), ex=300) # 5 min cache
    except Exception:
        pass # Don't fail if Redis is down

    return result
