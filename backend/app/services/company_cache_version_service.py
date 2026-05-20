# services/company_cache_version_service.py

from sqlalchemy.orm import Session

from app.models.company_cache_version import CompanyCacheVersion


class CompanyCacheVersionService:

    @staticmethod
    def get_or_create(db: Session, company_id):
        version = (
            db.query(CompanyCacheVersion)
            .filter(CompanyCacheVersion.company_id == company_id)
            .first()
        )

        if not version:
            version = CompanyCacheVersion(company_id=company_id)
            db.add(version)
            db.commit()
            db.refresh(version)

        return version

    @staticmethod
    def increment_profile_version(db: Session, company_id):
        version = CompanyCacheVersionService.get_or_create(db, company_id)
        version.profile_version += 1
        db.commit()

    @staticmethod
    def increment_settings_version(db: Session, company_id):
        version = CompanyCacheVersionService.get_or_create(db, company_id)
        version.settings_version += 1
        db.commit()

    @staticmethod
    def increment_voice_version(db: Session, company_id):
        version = CompanyCacheVersionService.get_or_create(db, company_id)
        version.voice_version += 1
        db.commit()