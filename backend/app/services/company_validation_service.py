# services/company_validation_service.py

from sqlalchemy.orm import Session

from app.models.company import Company


class CompanyValidationService:

    @staticmethod
    def validate_unique_slug(db: Session, company_slug: str):
        exists = (
            db.query(Company.id)
            .filter(Company.company_slug == company_slug)
            .first()
        )

        if exists:
            raise Exception("Company slug already exists")

    @staticmethod
    def validate_unique_support_email(
        db: Session,
        support_email: str
    ):
        exists = (
            db.query(Company.id)
            .filter(Company.support_email == support_email)
            .first()
        )

        if exists:
            raise Exception("Support email already exists")