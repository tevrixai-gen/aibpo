class WorkerAutoScalingService:

    MIN_WORKERS = 2
    MAX_WORKERS = 50

    @classmethod
    def get_required_workers(cls, active_calls: int):
        if active_calls < 50:
            return cls.MIN_WORKERS

        workers = active_calls // 25

        if workers > cls.MAX_WORKERS:
            return cls.MAX_WORKERS

        return workers

from celery import shared_task
from app.services.webhook.webhook_delivery_service import WebhookDeliveryService


@shared_task(bind=True, max_retries=5)
def retry_webhook_delivery(self, webhook_id):
    try:
        WebhookDeliveryService.retry(webhook_id)
    except Exception as exc:
        raise self.retry(exc=exc, countdown=30)