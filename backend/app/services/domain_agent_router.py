from app.services.cache.redis_domain_cache import RedisDomainCacheService
from app.repositories.domain.company_domain_repository import CompanyDomainRepository
from app.repositories.domain.domain_override_repository import DomainOverrideRepository


class DomainAgentRouter:

    @staticmethod
    async def get_domain_context(company_id, domain_id):
        cache_key = f"domain_context:{company_id}:{domain_id}"
        cached = await RedisDomainCacheService.get(cache_key)

        if cached:
            return cached

        company_domain = await CompanyDomainRepository.get_company_domain(
            company_id=company_id,
            domain_id=domain_id
        )

        override = await DomainOverrideRepository.get_override(
            company_id=company_id,
            domain_id=domain_id
        )

        payload = {
            "company_id": str(company_id),
            "domain_id": str(domain_id),
            "company_domain": company_domain,
            "override": override
        }

        await RedisDomainCacheService.set(cache_key, payload, ttl=900)

        return payload