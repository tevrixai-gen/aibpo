# schemas/company_api_key.py

from datetime import datetime
from pydantic import BaseModel, Field


class CompanyApiKeyCreateSchema(BaseModel):
    key_name: str = Field(..., max_length=100)
    expires_in_days: int = 365


class CompanyApiKeyResponseSchema(BaseModel):
    success: bool
    api_key: str
    key_name: str
    expires_at: datetime