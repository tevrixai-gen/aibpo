import uuid
import logging
from sqlalchemy.orm import Session
from app.models.ai_optimization import UserFeedback, ImplicitFeedback, BadCase, AIInteractionLog

logger = logging.getLogger(__name__)

class FeedbackService:
    """
    FAANG: Capture explicit and implicit feedback signals to close the loop.
    """
    
    @staticmethod
    async def record_user_feedback(
        db: Session,
        tenant_id: uuid.UUID,
        log_id: uuid.UUID,
        rating: int,
        comment: str = None
    ):
        try:
            feedback = UserFeedback(
                id=uuid.uuid4(),
                tenant_id=tenant_id,
                log_id=log_id,
                rating=rating,
                comment=comment
            )
            db.add(feedback)
            
            # If rating is very low, automatically flag as a bad case
            if rating <= 2:
                # Fetch log details
                log = db.query(AIInteractionLog).filter(AIInteractionLog.id == log_id).first()
                if log:
                    bad_case = BadCase(
                        id=uuid.uuid4(),
                        input_text=log.input_text,
                        response_text=log.response_text,
                        reason=f"User rating: {rating}. Comment: {comment}",
                        tenant_id=tenant_id
                    )
                    db.add(bad_case)
            
            db.commit()
        except Exception as e:
            logger.error(f"Failed to record user feedback: {e}")
            db.rollback()

    @staticmethod
    async def record_implicit_signal(
        db: Session,
        tenant_id: uuid.UUID,
        log_id: uuid.UUID,
        signal: str,
        value: float
    ):
        try:
            feedback = ImplicitFeedback(
                id=uuid.uuid4(),
                tenant_id=tenant_id,
                log_id=log_id,
                signal=signal,
                value=value
            )
            db.add(feedback)
            db.commit()
        except Exception as e:
            logger.error(f"Failed to record implicit signal: {e}")
            db.rollback()

feedback_service = FeedbackService()
