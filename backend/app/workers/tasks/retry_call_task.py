# app/workers/tasks/retry_call_task.py
from app.workers.celery_app import celery_app
import logging

logger = logging.getLogger(__name__)


@celery_app.task(
    name="app.workers.tasks.retry_call_task.retry_failed_call",
    bind=True, max_retries=3, default_retry_delay=60,
    queue="sip_queue",
)
def retry_failed_call(self, call_id: str, company_id: str, attempt: int = 1):
    """Retry a failed outbound call up to max_retries times."""
    try:
        logger.info(f"[RetryCall] call_id={call_id} attempt={attempt}")
        # TODO: trigger outbound_dialer
    except Exception as exc:
        raise self.retry(exc=exc)
