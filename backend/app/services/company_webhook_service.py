# services/company_webhook_service.py

import hmac
import hashlib
import requests
import json


class CompanyWebhookService:

    @staticmethod
    def generate_signature(secret_key, payload):
        return hmac.new(
            secret_key.encode(),
            json.dumps(payload).encode(),
            hashlib.sha256
        ).hexdigest()

    @staticmethod
    def send_webhook(webhook_url, secret_key, payload):
        signature = CompanyWebhookService.generate_signature(
            secret_key=secret_key,
            payload=payload
        )

        headers = {
            "Content-Type": "application/json",
            "X-Signature": signature
        }

        response = requests.post(
            webhook_url,
            json=payload,
            headers=headers,
            timeout=5
        )

        return response.status_code