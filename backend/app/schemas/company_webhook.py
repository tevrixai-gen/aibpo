# schemas/company_webhook.py

from pydantic import BaseModel, HttpUrl, Field


class CompanyWebhookCreateSchema(BaseModel):
    webhook_name: str = Field(..., max_length=100)
    webhook_url: HttpUrl
    event_type: str = Field(..., max_length=100)
    secret_key: str