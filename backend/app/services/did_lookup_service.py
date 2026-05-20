from app.repositories.sip.did_repository import DIDRepository
from app.services.cache.redis_did_cache import RedisDidCacheService


class DIDLookupService:

    @staticmethod
    async def lookup(phone_number: str):
        cached = await RedisDidCacheService.get_mapping(phone_number)
        if cached:
            return cached

        did_mapping = await DIDRepository.get_by_phone_number(phone_number)

        if not did_mapping:
            return None

        payload = {
            "company_id": str(did_mapping.company_id),
            "domain_id": str(did_mapping.domain_id),
            "sip_provider_id": str(did_mapping.sip_provider_id)
        }

        await RedisDidCacheService.set_mapping(phone_number, payload)

        return payload