# app/services/call_event_service.py

from app.models.call_event import CallEvent

class CallEventService:

    @staticmethod
    def create_event(db, payload: dict):
        event = CallEvent(**payload)
        db.add(event)
        db.commit()
        db.refresh(event)
        return event