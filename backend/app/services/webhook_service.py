# app/services/webhook_service.py

import httpx
from app.repositories.webhook_repository import WebhookRepository


class WebhookService:
    def __init__(self, webhook_repository: WebhookRepository):
        self.webhook_repository = webhook_repository

    async def send_webhook(self, payload: dict):
        target_url = payload.get("target_url")

        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(target_url, json=payload)

        webhook_log = {
            "event_name": payload.get("event_name"),
            "target_url": target_url,
            "request_payload": str(payload),
            "response_payload": response.text,
            "status_code": response.status_code,
            "delivery_status": "success" if response.status_code < 400 else "failed"
        }

        self.webhook_repository.create_log(webhook_log)

        return webhook_log

import hashlib
import hmac


class WebhookSignatureService:

    @staticmethod
    def validate(payload: bytes, secret: str, signature: str):
        computed_signature = hmac.new(
            secret.encode(),
            payload,
            hashlib.sha256
        ).hexdigest()

        return hmac.compare_digest(computed_signature, signature)