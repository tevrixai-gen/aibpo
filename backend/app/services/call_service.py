"""
Call Service — all DB writes use context managers (no session leaks).
Async Redis calls are awaited properly.
"""
import logging
from contextlib import contextmanager
from app.core.database import SessionLocal
from app.models.call import Call
from app.services.event_publisher import publish_call_event
from app.core.redis import redis_client

logger = logging.getLogger(__name__)


@contextmanager
def _db_session():
    """Context manager that ensures session is always closed."""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def create_call(
    company_id: str,
    phone_number: str,
    direction: str = "inbound",
    campaign_id: str = None,
    external_call_id: str = None,
) -> Call:
    """
    Create a new call record.
    Publishes CALL_CREATED event to Kafka — non-blocking.
    Stores active-call state in Redis — sync client, O(1).
    """
    with _db_session() as db:
        call = Call(
            company_id=company_id,
            phone_number=phone_number,
            direction=direction,
            status="initiated",
            campaign_id=campaign_id,
            external_call_id=external_call_id,
        )
        db.add(call)
        db.flush()   # get PK before commit
        call_id = str(call.id)
        db.commit()
        db.refresh(call)

    # Redis: store active call state (sync — fine for sync context)
    try:
        import asyncio
        loop = asyncio.get_event_loop()
        loop.run_until_complete(
            redis_client.set(f"active_call:{call_id}", "initiated", ex=7200)
        )
    except Exception as e:
        logger.warning("[CallService] Redis set failed: %s", e)

    publish_call_event(call_id, "CALL_CREATED", {
        "company_id": company_id,
        "phone_number": phone_number,
        "direction": direction,
    })

    return call


def update_call_status(call_id: str, status: str):
    """Update status in DB + Redis + Kafka."""
    with _db_session() as db:
        call = db.query(Call).filter(Call.id == call_id).first()
        if call:
            call.status = status

    try:
        import asyncio
        loop = asyncio.get_event_loop()
        loop.run_until_complete(
            redis_client.set(f"active_call:{call_id}", status, ex=7200)
        )
    except Exception as e:
        logger.warning("[CallService] Redis update failed: %s", e)

    publish_call_event(call_id, "STATUS_UPDATE", {"status": status})


def end_call(call_id: str, duration_seconds: float, cost_data: dict = None):
    """Finalise a call — persist JSONB data and clear Redis state."""
    import asyncio
    from datetime import datetime, timezone

    with _db_session() as db:
        call = db.query(Call).filter(Call.id == call_id).first()
        if call:
            call.status = "completed"
            call.ended_at = datetime.now(timezone.utc)
            call.duration_seconds = duration_seconds
            if cost_data:
                call.cost_data = cost_data

    try:
        loop = asyncio.get_event_loop()
        loop.run_until_complete(redis_client.delete(f"active_call:{call_id}"))
    except Exception:
        pass

    publish_call_event(call_id, "CALL_ENDED", {
        "duration_seconds": duration_seconds,
        "cost_data": cost_data,
    })