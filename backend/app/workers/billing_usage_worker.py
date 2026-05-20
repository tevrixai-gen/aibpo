from celery import shared_task
from app.services.billing.billing_usage_service import BillingUsageService


@shared_task
def aggregate_company_usage():
    BillingUsageService.aggregate_usage()