from pydantic import BaseModel
from typing import Optional, List, Any
from uuid import UUID

class ResponseBase(BaseModel):
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None

class SipProviderCreate(BaseModel):
    provider_name: str
    display_name: str
    priority_order: int = 1
    max_concurrent_calls: int = 100

class SipNumberCreate(BaseModel):
    sip_provider_id: UUID
    phone_number: str
    country_code: str
    language_code: Optional[str] = "en"
    campaign_name: Optional[str] = None
    routing_priority: int = 1
    max_concurrent_calls: int = 10
    calls_per_minute_limit: int = 60

class SipCredentialsCreate(BaseModel):
    account_sid: Optional[str] = None
    auth_token: Optional[str] = None
    api_key: Optional[str] = None
    api_secret: Optional[str] = None

class SipFailoverRuleCreate(BaseModel):
    secondary_provider_id: Optional[UUID] = None
    tertiary_provider_id: Optional[UUID] = None
    max_retry_attempts: int = 3
    retry_delay_seconds: int = 10
