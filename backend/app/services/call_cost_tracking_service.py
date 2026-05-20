import logging
from sqlalchemy.orm import Session
from app.models.call_cost_tracking import CallCostTracking

logger = logging.getLogger(__name__)

class CallCostTrackingService:
    @staticmethod
    def track(db: Session, call_id: str, tokens: int, seconds: float):
        # Calculate real-time costs
        cost = (tokens * 0.0001) + (seconds * 0.002)
        
        # Save to database
        try:
            CallCostTrackingService.save_cost(db, call_id, cost)
        except Exception as e:
            logger.error(f"Failed to track cost for {call_id}: {e}")

    @staticmethod
    def save_cost(db: Session, call_id: str, cost: float):
        record = db.query(CallCostTracking).filter(CallCostTracking.call_session_id == call_id).first()
        if not record:
            record = CallCostTracking(call_session_id=call_id)
            db.add(record)
            
        record.total_cost = (record.total_cost or 0) + cost
        db.commit()
