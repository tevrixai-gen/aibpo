from app.kafka.consumer import consumer


def process_webhook_event(payload: dict):
    print("Processing webhook event", payload)


for message in consumer:
    if message.topic == "webhook-events":
        process_webhook_event(message.value)

from celery import shared_task
from app.services.webhook.webhook_delivery_service import WebhookDeliveryService


@shared_task(bind=True, max_retries=5)
def retry_webhook_delivery(self, webhook_id):
    try:
        WebhookDeliveryService.retry(webhook_id)
    except Exception as exc:
        raise self.retry(exc=exc, countdown=30)