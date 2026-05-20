# app/repositories/webhook_repository.py

from sqlalchemy.orm import Session
from app.models.webhook_log import WebhookLog
from app.models.webhook_retry_log import WebhookRetryLog
from app.models.webhook_subscription import WebhookSubscription
from app.models.webhook_delivery_attempt import WebhookDeliveryAttempt


class WebhookRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_log(self, payload: dict):
        log = WebhookLog(**payload)
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log

    def create_retry_log(self, payload: dict):
        retry_log = WebhookRetryLog(**payload)
        self.db.add(retry_log)
        self.db.commit()
        self.db.refresh(retry_log)
        return retry_log

    def create_subscription(self, payload: dict):
        subscription = WebhookSubscription(**payload)
        self.db.add(subscription)
        self.db.commit()
        self.db.refresh(subscription)
        return subscription

    def create_delivery_attempt(self, payload: dict):
        delivery = WebhookDeliveryAttempt(**payload)
        self.db.add(delivery)
        self.db.commit()
        self.db.refresh(delivery)
        return delivery