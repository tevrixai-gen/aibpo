# app/workers/tasks/email_task.py
from app.workers.celery_app import celery_app
import logging

logger = logging.getLogger(__name__)


@celery_app.task(
    name="app.workers.tasks.email_task.send_email",
    bind=True, max_retries=3, default_retry_delay=10,
    queue="notification",
)
def send_email(self, to: str, subject: str, body: str = "", company_id: str = None):
    """Send transactional email. Retried up to 3× on failure."""
    try:
        logger.info(f"[EmailTask] Sending to={to} subject={subject}")
        # TODO: plug in SMTP / SendGrid / Resend client here
        # e.g. smtp_client.send(to, subject, body)
        logger.info(f"[EmailTask] Done to={to}")
    except Exception as exc:
        logger.error(f"[EmailTask] Failed: {exc}")
        raise self.retry(exc=exc)
