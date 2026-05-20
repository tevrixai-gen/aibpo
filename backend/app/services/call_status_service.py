# app/services/call_status_service.py

from app.models.call_status_history import CallStatusHistory

class CallStatusService:

    @staticmethod
    def add_status_history(
        db,
        call_id: str,
        previous_status: str,
        current_status: str,
        reason: str,
        changed_by: str
    ):
        history = CallStatusHistory(
            call_id=call_id,
            previous_status=previous_status,
            current_status=current_status,
            reason=reason,
            changed_by=changed_by
        )

        db.add(history)
        db.commit()
        db.refresh(history)

        return history