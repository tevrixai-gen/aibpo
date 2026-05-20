# services/company_service.py

from uuid import UUID
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from redis import Redis

from app.models.company import Company, CompanyWorkingHours
from app.schemas.company_schema import CompanyProfileCreateSchema, CompanyProfileUpdateSchema
from app.services.company_validation_service import CompanyValidationService
from app.services.company_bootstrap_service import CompanyBootstrapService
from app.services.company_cache_service import CompanyCacheService


class CompanyService:

    @staticmethod
    def get_company_by_id(db: Session, redis_client: Redis, company_id: UUID) -> Optional[Dict[str, Any]]:
        """Gets company profile with Cache-Aside pattern."""
        return CompanyCacheService.get_company_profile(db, redis_client, company_id)

    @staticmethod
    def get_complete_context(db: Session, redis_client: Redis, company_id: UUID) -> Dict[str, Any]:
        """Gets full company context for performance-critical logic."""
        return {
            "profile": CompanyCacheService.get_company_profile(db, redis_client, company_id),
            "settings": CompanyCacheService.get_company_settings(db, redis_client, company_id),
            "languages": CompanyCacheService.get_company_languages(db, redis_client, company_id),
            "working_hours": CompanyCacheService.get_company_working_hours(db, redis_client, company_id),
            "voice_settings": CompanyCacheService.get_company_voice_settings(db, redis_client, company_id),
        }

    @staticmethod
    def create_company(db: Session, redis_client: Redis, payload: CompanyProfileCreateSchema, tenant_id: UUID) -> Company:
        """Creates a new company with validation and bootstrapping."""
        CompanyValidationService.validate_unique_slug(db=db, company_slug=payload.company_slug)
        CompanyValidationService.validate_unique_support_email(db=db, support_email=payload.support_email)

        company = Company(
            tenant_id=tenant_id,
            company_name=payload.company_name,
            company_slug=payload.company_slug,
            company_logo_url=payload.company_logo_url,
            company_type=payload.company_type,
            business_type=payload.business_type,
            subscription_plan=payload.subscription_plan,
            support_email=payload.support_email,
            support_phone=payload.support_phone,
            country=payload.country,
            timezone=payload.timezone,
            preferred_language=payload.preferred_language,
            allowed_concurrent_calls=payload.allowed_concurrent_calls,
        )

        db.add(company)
        db.commit()
        db.refresh(company)

        # Bootstrap dependencies
        CompanyBootstrapService.create_default_company_dependencies(db=db, company_id=company.id)
        # Warm cache
        CompanyCacheService.get_company_profile(db, redis_client, company.id)

        return company

    @staticmethod
    def update_company(db: Session, redis_client: Redis, company_id: UUID, payload: CompanyProfileUpdateSchema) -> Optional[Company]:
        """Updates company with Write-Through caching (Invalidate)."""
        company = db.query(Company).filter(Company.id == company_id).first()
        if not company:
            return None

        update_data = payload.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(company, key, value)

        db.commit()
        db.refresh(company)
        CompanyCacheService.invalidate_company_cache(redis_client, company_id)
        CompanyCacheService.get_company_profile(db, redis_client, company_id)

        return company

    @staticmethod
    def get_company_settings(db: Session, redis_client: Redis, company_id: UUID) -> Optional[Dict[str, Any]]:
        return CompanyCacheService.get_company_settings(db, redis_client, company_id)

    @staticmethod
    def update_company_settings(db: Session, redis_client: Redis, company_id: UUID, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        from app.models.company import CompanySettings
        settings = db.query(CompanySettings).filter(CompanySettings.company_id == company_id).first()
        if not settings:
            return None
        
        for key, value in payload.items():
            if hasattr(settings, key):
                setattr(settings, key, value)
        
        db.commit()
        db.refresh(settings)
        CompanyCacheService.invalidate_company_cache(redis_client, company_id)
        return CompanyCacheService.get_company_settings(db, redis_client, company_id)

    # Working Hours & Holiday Mode
    @staticmethod
    def get_company_working_hours(db: Session, redis_client: Redis, company_id: UUID) -> list:
        return CompanyCacheService.get_company_working_hours(db, redis_client, company_id)

    @staticmethod
    def update_company_working_hours(db: Session, redis_client: Redis, company_id: UUID, payload: List[Dict[str, Any]]):
        # Implementation to update multiple days
        for item in payload:
            day = db.query(CompanyWorkingHours).filter(
                CompanyWorkingHours.company_id == company_id,
                CompanyWorkingHours.day_of_week == item['day_of_week']
            ).first()
            if day:
                for k, v in item.items():
                    setattr(day, k, v)
        db.commit()
        CompanyCacheService.invalidate_company_cache(redis_client, company_id)

    @staticmethod
    def get_holiday_mode(db: Session, company_id: UUID) -> Dict[str, Any]:
        """Step 78: Get global holiday mode."""
        # Using the first working hour entry as a global proxy or fallback
        wh = db.query(CompanyWorkingHours).filter(CompanyWorkingHours.company_id == company_id).first()
        return {
            "holiday_mode": wh.holiday_mode if wh else False,
            "holiday_message": wh.holiday_message if wh else ""
        }

    @staticmethod
    def update_holiday_mode(db: Session, redis_client: Redis, company_id: UUID, holiday_mode: bool, holiday_message: str):
        """Step 79: Update global holiday mode."""
        db.query(CompanyWorkingHours).filter(CompanyWorkingHours.company_id == company_id).update({
            "holiday_mode": holiday_mode,
            "holiday_message": holiday_message
        })
        db.commit()
        CompanyCacheService.invalidate_company_cache(redis_client, company_id)

    @staticmethod
    def get_company_languages(db: Session, redis_client: Redis, company_id: UUID) -> list:
        return CompanyCacheService.get_company_languages(db, redis_client, company_id)

    @staticmethod
    def update_company_languages(db: Session, redis_client: Redis, company_id: UUID, payload: List[Dict[str, Any]]):
        from app.models.company import CompanyLanguage
        for item in payload:
            lang = db.query(CompanyLanguage).filter(
                CompanyLanguage.company_id == company_id,
                CompanyLanguage.language_code == item['language_code']
            ).first()
            if lang:
                for k, v in item.items():
                    setattr(lang, k, v)
            else:
                new_lang = CompanyLanguage(company_id=company_id, **item)
                db.add(new_lang)
        db.commit()
        CompanyCacheService.invalidate_company_cache(redis_client, company_id)

    # Concurrency Management
    @staticmethod
    def get_active_calls(redis_client: Redis, company_id: UUID) -> int:
        key = f"company:{company_id}:active_calls"
        val = redis_client.get(key)
        return int(val) if val else 0

    @staticmethod
    def increment_active_calls(redis_client: Redis, company_id: UUID) -> int:
        key = f"company:{company_id}:active_calls"
        return redis_client.incr(key)

    @staticmethod
    def decrement_active_calls(redis_client: Redis, company_id: UUID) -> int:
        key = f"company:{company_id}:active_calls"
        curr = redis_client.decr(key)
        if curr < 0:
            redis_client.set(key, 0)
            return 0
        return curr

    # Status & Utility
    @staticmethod
    def update_company_status(db: Session, redis_client: Redis, company_id: UUID, is_active: bool) -> bool:
        company = db.query(Company).filter(Company.id == company_id).first()
        if not company: return False
        company.is_active = is_active
        db.commit()
        CompanyCacheService.invalidate_company_cache(redis_client, company_id)
        return True

    @staticmethod
    def soft_delete_company(db: Session, redis_client: Redis, company_id: UUID) -> bool:
        return CompanyService.update_company_status(db, redis_client, company_id, False)

    @staticmethod
    def complete_onboarding(db: Session, redis_client: Redis, company_id: UUID) -> bool:
        company = db.query(Company).filter(Company.id == company_id).first()
        if not company: return False
        company.onboarding_completed = True
        company.onboarding_step = 5
        db.commit()
        CompanyCacheService.invalidate_company_cache(redis_client, company_id)
        return True

    @staticmethod
    def refresh_cache(db: Session, redis_client: Redis, company_id: UUID) -> bool:
        CompanyCacheService.invalidate_company_cache(redis_client, company_id)
        CompanyCacheService.get_company_profile(db, redis_client, company_id)
        return True