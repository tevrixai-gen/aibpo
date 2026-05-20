from celery import shared_task
from app.services.sip.sip_retry_service import SipRetryService


@shared_task(bind=True, max_retries=3)
def retry_failed_provider_call(self, provider_id, payload):
    try:
        SipRetryService.retry(provider_id=provider_id, payload=payload)
    except Exception as exc:
        raise self.retry(exc=exc, countdown=10)

from celery import shared_task


@shared_task
def monitor_provider_outages():
    return {
        "status": "running",
        "message": "Provider outage monitoring active"
    }