from celery import shared_task
from app.services.domain.domain_cache_service import DomainCacheService


@shared_task
def refresh_domain_cache():
    DomainCacheService.refresh_all_domains()