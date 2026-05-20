from celery import shared_task
from app.services.sip.sip_health_service import SipHealthService


@shared_task
def run_sip_provider_health_checks():
    SipHealthService.run_all_provider_checks()