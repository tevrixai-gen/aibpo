# services/company_webhook_event_service.py

from sqlalchemy.orm import Session

from app.models.company_webhook import CompanyWebhook
from app.services.company_webhook_service import CompanyWebhookService


class CompanyWebhookEventService:

    @staticmethod
    def trigger_event(
        db: Session,
        company_id,
        event_type,
        payload
    ):
        webhooks = (
            db.query(CompanyWebhook)
            .filter(
                CompanyWebhook.company_id == company_id,
                CompanyWebhook.event_type == event_type,
                CompanyWebhook.is_active.is_(True)
            )
            .all()
        )

        for webhook in webhooks:
            CompanyWebhookService.send_webhook(
                webhook_url=webhook.webhook_url,
                secret_key=webhook.secret_key,
                payload=payload
            )