# app/workers/tasks/webhook_task.py
from app.workers.celery_app import celery_app
import logging, httpx

logger = logging.getLogger(__name__)


@celery_app.task(
    name="app.workers.tasks.webhook_task.deliver_webhook",
    bind=True, max_retries=5, default_retry_delay=30,
    queue="notification",
    soft_time_limit=30, time_limit=45,
)
def deliver_webhook(self, webhook_url: str, payload: dict, headers: dict = None):
    """
    Deliver webhook with exponential back-off retries.
    Retry delays: 30s → 60s → 120s → 240s → 480s
    """
    try:
        delay = 30 * (2 ** self.request.retries)
        resp = httpx.post(webhook_url, json=payload, headers=headers or {}, timeout=10)
        resp.raise_for_status()
        logger.info(f"[WebhookTask] Delivered url={webhook_url} status={resp.status_code}")
    except Exception as exc:
        logger.warning(f"[WebhookTask] Retry {self.request.retries} url={webhook_url}: {exc}")
        raise self.retry(exc=exc, countdown=30 * (2 ** self.request.retries))


@celery_app.task(
    name="app.workers.tasks.webhook_task.retry_failed_calls",
    bind=True, max_retries=3, default_retry_delay=60,
    queue="sip_queue",
)
def retry_failed_calls(self, call_id: str, company_id: str):
    """Re-queue failed outbound calls after configurable delay."""
    try:
        logger.info(f"[RetryCallTask] Retrying call_id={call_id}")
        # TODO: outbound_dialer.retry(call_id)
    except Exception as exc:
        raise self.retry(exc=exc)
