# services/company_api_key_service.py

import secrets
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models.company_api_key import CompanyApiKey


class CompanyApiKeyService:

    @staticmethod
    def generate_api_key():
        return secrets.token_urlsafe(48)

    @staticmethod
    def create_api_key(
        db: Session,
        company_id,
        key_name,
        expires_in_days=365
    ):
        api_key = CompanyApiKey(
            company_id=company_id,
            key_name=key_name,
            api_key=CompanyApiKeyService.generate_api_key(),
            expires_at=datetime.utcnow() + timedelta(days=expires_in_days)
        )

        db.add(api_key)
        db.commit()
        db.refresh(api_key)

        return api_key