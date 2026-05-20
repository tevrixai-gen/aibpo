# services/company_cache_service.py

import json
from typing import Optional, Any, Dict
from uuid import UUID

from redis import Redis
from sqlalchemy.orm import Session

from app.models.company import (
    Company,
    CompanySettings,
    CompanyLanguage,
    CompanyVoiceSettings,
    CompanyWorkingHours,
)
from app.core.performance import get_ttl_with_jitter


class CompanyCacheService:
    CACHE_VERSION = "v2"  # Bump version due to schema change
    BASE_TTL = 3600  # 1 hour

    @staticmethod
    def _get_key(company_id: UUID, resource: str) -> str:
        return f"company:{company_id}:{resource}:{CompanyCacheService.CACHE_VERSION}"

    @staticmethod
    def get_company_profile(
        db: Session,
        redis_client: Redis,
        company_id: UUID
    ) -> Optional[Dict[str, Any]]:
        """Gets company profile with Cache-Aside pattern."""
        cache_key = CompanyCacheService._get_key(company_id, "profile")
        cached_data = redis_client.hgetall(cache_key)

        if cached_data:
            try:
                from app.services.file_storage_service import FileStorageService
                return {
                    "id": str(cached_data.get("id")) if cached_data.get("id") else None,
                    "tenant_id": str(cached_data.get("tenant_id")) if cached_data.get("tenant_id") else None,
                    "company_name": cached_data.get("company_name"),
                    "company_slug": cached_data.get("company_slug"),
                    "company_type": cached_data.get("company_type"),
                    "business_type": cached_data.get("business_type"),
                    "subscription_plan": cached_data.get("subscription_plan"),
                    "support_email": cached_data.get("support_email"),
                    "support_phone": cached_data.get("support_phone"),
                    "country": cached_data.get("country"),
                    "timezone": cached_data.get("timezone"),
                    "preferred_language": cached_data.get("preferred_language"),
                    "allowed_concurrent_calls": int(cached_data.get("allowed_concurrent_calls", 5)),
                    "is_active": cached_data.get("is_active") == "1",
                    "is_verified": cached_data.get("is_verified") == "1",
                    "onboarding_completed": cached_data.get("onboarding_completed") == "1",
                    "website_url": cached_data.get("website_url"),
                    "industry_category": cached_data.get("industry_category"),
                    "company_logo_url": FileStorageService.resolve_logo_url(cached_data.get("company_logo_object_key")),
                }
            except (ValueError, TypeError):
                pass

        company = (
            db.query(Company)
            .filter(Company.id == company_id)
            .first()
        )

        if not company:
            return None

        from app.services.file_storage_service import FileStorageService
        data = {
            "id": str(company.id),
            "tenant_id": str(company.tenant_id),
            "company_name": company.company_name,
            "company_slug": company.company_slug,
            "company_type": company.company_type.value if hasattr(company.company_type, 'value') else str(company.company_type),
            "business_type": company.business_type.value if hasattr(company.business_type, 'value') else str(company.business_type),
            "subscription_plan": company.subscription_plan.value if hasattr(company.subscription_plan, 'value') else str(company.subscription_plan),
            "support_email": company.support_email,
            "support_phone": company.support_phone,
            "country": company.country,
            "timezone": company.timezone,
            "preferred_language": company.preferred_language,
            "allowed_concurrent_calls": str(company.allowed_concurrent_calls),
            "is_active": "1" if company.is_active else "0",
            "is_verified": "1" if company.is_verified else "0",
            "onboarding_completed": "1" if company.onboarding_completed else "0",
            "website_url": company.website_url or "",
            "industry_category": company.industry_category or "",
            "company_logo_object_key": company.company_logo_object_key or "",
        }

        redis_client.hset(cache_key, mapping=data)
        redis_client.expire(cache_key, get_ttl_with_jitter(CompanyCacheService.BASE_TTL))

        # Convert back to clean dict for return
        return {
            **data,
            "is_active": company.is_active,
            "is_verified": company.is_verified,
            "onboarding_completed": company.onboarding_completed,
            "allowed_concurrent_calls": company.allowed_concurrent_calls,
            "company_logo_url": FileStorageService.resolve_logo_url(company.company_logo_object_key),
        }

    @staticmethod
    def get_company_settings(
        db: Session,
        redis_client: Redis,
        company_id: UUID
    ) -> Optional[dict]:
        cache_key = CompanyCacheService._get_key(company_id, "settings")
        cached_data = redis_client.hgetall(cache_key)

        if cached_data:
            return {k: (v == "1" if v in ["0", "1"] else v) for k, v in cached_data.items()}

        settings = (
            db.query(CompanySettings)
            .filter(CompanySettings.company_id == company_id)
            .first()
        )

        if not settings:
            return None

        data = {}
        for col in settings.__table__.columns:
            val = getattr(settings, col.name)
            if isinstance(val, bool):
                data[col.name] = "1" if val else "0"
            elif val is not None:
                data[col.name] = str(val)

        redis_client.hset(cache_key, mapping=data)
        redis_client.expire(cache_key, get_ttl_with_jitter(CompanyCacheService.BASE_TTL))

        return {k: (v == "1" if v in ["0", "1"] else v) for k, v in data.items()}

    @staticmethod
    def get_company_languages(
        db: Session,
        redis_client: Redis,
        company_id: UUID
    ) -> list:
        cache_key = CompanyCacheService._get_key(company_id, "languages")
        cached_data = redis_client.get(cache_key)

        if cached_data:
            return json.loads(cached_data)

        languages = (
            db.query(CompanyLanguage)
            .filter(
                CompanyLanguage.company_id == company_id,
                CompanyLanguage.is_active.is_(True)
            )
            .all()
        )

        data = [
            {
                "language_code": language.language_code,
                "language_name": language.language_name,
                "is_primary": language.is_primary,
            }
            for language in languages
        ]

        redis_client.setex(
            cache_key,
            get_ttl_with_jitter(CompanyCacheService.BASE_TTL * 6),
            json.dumps(data)
        )

        return data

    @staticmethod
    def get_company_working_hours(
        db: Session,
        redis_client: Redis,
        company_id: UUID
    ) -> list:
        cache_key = CompanyCacheService._get_key(company_id, "working_hours")
        cached_data = redis_client.get(cache_key)

        if cached_data:
            return json.loads(cached_data)

        working_hours = (
            db.query(CompanyWorkingHours)
            .filter(CompanyWorkingHours.company_id == company_id)
            .all()
        )

        data = [
            {
                "day_of_week": row.day_of_week,
                "start_time": row.start_time.strftime("%H:%M:%S") if row.start_time else "09:00:00",
                "end_time": row.end_time.strftime("%H:%M:%S") if row.end_time else "18:00:00",
                "is_open": row.is_open,
            }
            for row in working_hours
        ]

        redis_client.setex(
            cache_key,
            get_ttl_with_jitter(CompanyCacheService.BASE_TTL * 6),
            json.dumps(data)
        )

        return data

    @staticmethod
    def get_company_voice_settings(
        db: Session,
        redis_client: Redis,
        company_id: UUID
    ) -> Optional[dict]:
        cache_key = CompanyCacheService._get_key(company_id, "voice_settings")
        cached_data = redis_client.hgetall(cache_key)

        if cached_data:
            return cached_data

        voice = (
            db.query(CompanyVoiceSettings)
            .filter(CompanyVoiceSettings.company_id == company_id)
            .first()
        )

        if not voice:
            return None

        data = {}
        for col in voice.__table__.columns:
            val = getattr(voice, col.name)
            if val is not None:
                data[col.name] = str(val.value) if hasattr(val, 'value') else str(val)

        redis_client.hset(cache_key, mapping=data)
        redis_client.expire(cache_key, get_ttl_with_jitter(CompanyCacheService.BASE_TTL))

        return data

    @staticmethod
    def invalidate_company_cache(
        redis_client: Redis,
        company_id: UUID
    ) -> None:
        resources = [
            "profile", "settings", "languages", 
            "working_hours", "voice_settings", 
            "active_call_limit", "subscription"
        ]
        
        pipeline = redis_client.pipeline()
        for res in resources:
            pipeline.delete(CompanyCacheService._get_key(company_id, res))
        pipeline.execute()