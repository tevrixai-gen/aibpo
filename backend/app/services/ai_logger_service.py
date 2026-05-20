import uuid
import logging
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.ai_optimization import AIInteractionLog

logger = logging.getLogger(__name__)

class AILoggerService:
    """
    FAANG: Enterprise logging of AI interactions for optimization and auditing.
    """
    
    @staticmethod
    def log_interaction(
        db: Session,
        tenant_id: uuid.UUID,
        input_text: str,
        response_text: str,
        context_text: str,
        model: str,
        latency_ms: int,
        prompt_tokens: int = 0,
        completion_tokens: int = 0,
        version_id: str = "stable"
    ) -> uuid.UUID:
        try:
            log_entry = AIInteractionLog(
                id=uuid.uuid4(),
                tenant_id=tenant_id,
                input_text=input_text,
                response_text=response_text,
                context_text=context_text,
                model=model,
                latency_ms=latency_ms,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                version_id=version_id
            )
            db.add(log_entry)
            db.commit()
            return log_entry.id
        except Exception as e:
            logger.error(f"Failed to log AI interaction: {e}")
            db.rollback()
            return None

ai_logger = AILoggerService()
