# app/workers/tasks/notification_task.py
from app.workers.celery_app import celery_app
import logging

logger = logging.getLogger(__name__)


@celery_app.task(
    name="app.workers.tasks.notification_task.send_push_notification",
    bind=True, max_retries=3, default_retry_delay=10,
    queue="notification",
)
def send_push_notification(self, user_id: str, title: str, body: str, data: dict = None):
    try:
        logger.info(f"[NotifTask] Push user={user_id} title={title}")
        # TODO: FCM / APNs integration
    except Exception as exc:
        raise self.retry(exc=exc)


@celery_app.task(
    name="app.workers.tasks.notification_task.send_sms",
    bind=True, max_retries=3, default_retry_delay=15,
    queue="notification",
)
def send_sms(self, to: str, message: str, company_id: str = None):
    try:
        logger.info(f"[NotifTask] SMS to={to}")
        # TODO: Twilio / Exotel SMS integration
    except Exception as exc:
        raise self.retry(exc=exc)
