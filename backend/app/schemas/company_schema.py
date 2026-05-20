from datetime import datetime
from typing import List, Optional, Any
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, HttpUrl, field_validator, model_validator
import pytz
from app.models.company import CompanyTypeEnum, BusinessTypeEnum


class CompanyLogoUploadUrlSchema(BaseModel):
    filename: str = Field(..., min_length=1, max_length=255)
    content_type: str = Field(..., min_length=3, max_length=100)


class CompanyLogoUploadUrlResponse(BaseModel):
    upload_url: str
    file_url: str
    object_key: str


class OnboardingStatusResponse(BaseModel):
    completed_steps: List[str]
    pending_steps: List[str]
    progress_percentage: int
    current_step: int
    next_step: Optional[str] = None


class WorkingHourItemSchema(BaseModel):
    day_of_week: int = Field(..., ge=0, le=6)
    start_time: str = Field(..., pattern=r"^\d{2}:\d{2}$")
    end_time: str = Field(..., pattern=r"^\d{2}:\d{2}$")
    is_open: bool = True
    break_start_time: Optional[str] = Field(None, pattern=r"^\d{2}:\d{2}$")
    break_end_time: Optional[str] = Field(None, pattern=r"^\d{2}:\d{2}$")
    holiday_mode: Optional[bool] = False
    holiday_message: Optional[str] = None
    weekend_support_enabled: Optional[bool] = False


class CompanyLanguageItemSchema(BaseModel):
    language_code: str = Field(..., min_length=2, max_length=10)
    language_name: str = Field(..., min_length=2, max_length=100)
    is_primary: bool = False


class CompanySettingsUpdateSchema(BaseModel):
    enable_call_recording: Optional[bool] = None
    enable_call_transcription: Optional[bool] = None
    enable_sentiment_analysis: Optional[bool] = None
    enable_human_escalation: Optional[bool] = None
    enable_whatsapp_fallback: Optional[bool] = None
    enable_sms_fallback: Optional[bool] = None

    enable_email_notifications: Optional[bool] = None
    enable_call_summary: Optional[bool] = None
    enable_auto_retry: Optional[bool] = None
    enable_call_recording_download: Optional[bool] = None
    enable_transcript_download: Optional[bool] = None
    enable_agent_performance_tracking: Optional[bool] = None
    enable_real_time_dashboard: Optional[bool] = None

    branding_color: Optional[str] = None
    terms_url: Optional[HttpUrl] = None
    privacy_policy_url: Optional[HttpUrl] = None
    notification_email: Optional[EmailStr] = None

    default_retry_delay_seconds: Optional[int] = None
    max_queue_wait_time_seconds: Optional[int] = None

    default_llm_model: Optional[str] = None
    fallback_llm_model: Optional[str] = None
    default_tts_provider: Optional[str] = None
    fallback_tts_provider: Optional[str] = None


class CompanySubscriptionPlanRequest(BaseModel):
    plan_name: str = Field(..., min_length=3, max_length=100)
    billing_cycle: Optional[str] = Field(None, min_length=3, max_length=50)
    auto_renew: Optional[bool] = None


class CompanySubscriptionPlanUpdateSchema(BaseModel):
    billing_cycle: Optional[str] = Field(None, min_length=3, max_length=50)
    auto_renew: Optional[bool] = None


class CompanyVoiceSettingsSchema(BaseModel):
    voice_provider: Optional[str] = None
    voice_gender: Optional[str] = None
    voice_preference: Optional[str] = None
    voice_language: Optional[str] = None
    speaking_speed: Optional[int] = Field(None, ge=50, le=200)
    volume: Optional[int] = Field(None, ge=0, le=100)
    pitch: Optional[int] = Field(None, ge=-20, le=20)
    is_active: Optional[bool] = None


class CompanyBasicInfoUpdateSchema(BaseModel):
    """Identity-level info. Requires dedicated API."""
    company_name: Optional[str] = Field(None, min_length=2, max_length=255)
    website_url: Optional[HttpUrl] = None
    industry_category: Optional[str] = None
    tax_number: Optional[str] = None
    gst_number: Optional[str] = None
    billing_email: Optional[EmailStr] = None
    billing_phone: Optional[str] = None


class CompanyProfileCreateSchema(BaseModel):
    """Used for initial onboarding (Step 1)."""
    company_name: Optional[str] = Field(None, min_length=2, max_length=255)
    company_type: CompanyTypeEnum
    business_type: BusinessTypeEnum
    country: str
    timezone: str = Field(..., description="IANA Timezone, e.g., Asia/Kolkata")
    support_email: EmailStr
    support_phone: str
    preferred_language: str = "en"
    allowed_concurrent_calls: int = 5

    @field_validator("company_type", mode="before")
    @classmethod
    def normalize_company_type(cls, v: Any) -> Any:
        if isinstance(v, str):
            return v.lower()
        return v

    @field_validator("business_type", mode="before")
    @classmethod
    def normalize_business_type(cls, v: Any) -> Any:
        if isinstance(v, str):
            return v.lower().replace(" ", "_")
        return v

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, v: str) -> str:
        if v not in pytz.all_timezones:
            raise ValueError(f"Invalid IANA timezone: {v}")
        return v


class CompanyProfileCreateResponse(BaseModel):
    company_id: UUID
    onboarding_step: int
    next_step: str


class CompanyProfileUpdateSchema(BaseModel):
    """Full configuration update (no identity fields)."""
    company_name: Optional[str] = Field(None, min_length=2, max_length=255)
    company_type: CompanyTypeEnum
    business_type: BusinessTypeEnum
    support_email: EmailStr
    support_phone: str
    country: str
    timezone: str
    preferred_language: str
    allowed_concurrent_calls: int

    @field_validator("company_type", mode="before")
    @classmethod
    def normalize_company_type(cls, v: Any) -> Any:
        if isinstance(v, str):
            return v.lower()
        return v

    @field_validator("business_type", mode="before")
    @classmethod
    def normalize_business_type(cls, v: Any) -> Any:
        if isinstance(v, str):
            return v.lower().replace(" ", "_")
        return v

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, v: str) -> str:
        if v not in pytz.all_timezones:
            raise ValueError(f"Invalid IANA timezone: {v}")
        return v


class CompanyProfilePatchSchema(BaseModel):
    """Partial configuration update (FAANG-level PATCH support)."""
    company_name: Optional[str] = None
    company_type: Optional[CompanyTypeEnum] = None
    business_type: Optional[BusinessTypeEnum] = None
    support_email: Optional[EmailStr] = None
    support_phone: Optional[str] = None
    country: Optional[str] = None
    timezone: Optional[str] = None
    preferred_language: Optional[str] = None
    allowed_concurrent_calls: Optional[int] = None

    @field_validator("company_type", mode="before")
    @classmethod
    def normalize_company_type(cls, v: Any) -> Any:
        if isinstance(v, str):
            return v.lower()
        return v

    @field_validator("business_type", mode="before")
    @classmethod
    def normalize_business_type(cls, v: Any) -> Any:
        if isinstance(v, str):
            return v.lower().replace(" ", "_")
        return v

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, v: Optional[str]) -> Optional[str]:
        if v and v not in pytz.all_timezones:
            raise ValueError(f"Invalid IANA timezone: {v}")
        return v


class CompanySubscriptionPlanResponse(BaseModel):
    plan_name: str
    price_per_month: Optional[float] = None
    max_agents: Optional[int] = None
    max_monthly_minutes: Optional[int] = None
    max_concurrent_calls: Optional[int] = None
    features: Optional[List[str]] = None


class CompanyVoiceSettingsResponse(BaseModel):
    voice_provider: Optional[str] = None
    voice_gender: Optional[str] = None
    voice_language: Optional[str] = None
    speaking_speed: Optional[int] = None
    volume: Optional[int] = None
    pitch: Optional[int] = None
    is_active: bool


class CompanyProfileResponse(BaseModel):
    id: UUID
    company_name: str
    company_slug: str
    company_logo_url: Optional[str] = None
    company_type: CompanyTypeEnum
    business_type: BusinessTypeEnum
    subscription_plan: str
    support_email: str
    support_phone: str
    country: str
    timezone: str
    preferred_language: str
    allowed_concurrent_calls: int
    onboarding_completed: bool
    working_hours: List[WorkingHourItemSchema] = []
    languages: List[CompanyLanguageItemSchema] = []
    voice_settings: Optional[CompanyVoiceSettingsResponse] = None
    settings: Optional[CompanySettingsUpdateSchema] = None
    
    # Basic Info fields
    website_url: Optional[str] = None
    industry_category: Optional[str] = None
    
    # Workspace Status
    readiness_score: int = 0
    workspace_status: str = "draft"
    activation_progress: dict = {}
    
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class LogoUpdate(BaseModel):
    object_key: str

# FAANG-LEVEL SCHEMAS
class CompanyLanguageBulkUpdate(BaseModel):
    languages: List[str]

class CompanyVoicePatchSchema(BaseModel):
    voice_provider: Optional[str] = None
    voice_id: Optional[str] = None
    speech_rate: Optional[float] = None
    pitch: Optional[float] = None

class CompanySubscriptionPatchSchema(BaseModel):
    plan: str
    billing_cycle: Optional[str] = "monthly"

class CompanyFullConfigResponse(BaseModel):
    company: dict
    settings: dict
    support: dict
    working_hours: List[dict]
    languages: List[str]
    voice: dict
    subscription: dict

class CompanyFeaturePatchSchema(BaseModel):
    ai_enabled: Optional[bool] = None
    call_recording: Optional[bool] = None
    auto_retry: Optional[bool] = None
    sentiment_analysis: Optional[bool] = None
    human_escalation: Optional[bool] = None

class CompanyRateLimitPatchSchema(BaseModel):
    max_calls_per_minute: Optional[int] = None
    max_concurrent_calls: Optional[int] = None

class CompanyWebhookPatchSchema(BaseModel):
    call_completed_url: Optional[HttpUrl] = None
    call_failed_url: Optional[HttpUrl] = None
    onboarding_completed_url: Optional[HttpUrl] = None

class CompanyConfigValidateRequest(BaseModel):
    working_hours: Optional[List[dict]] = None
    languages: Optional[List[str]] = None
    voice: Optional[dict] = None

class CompanyConfigValidateResponse(BaseModel):
    valid: bool
    errors: List[str] = []

class CompanyTestConfigRequest(BaseModel):
    time: datetime = Field(default_factory=datetime.utcnow)

class CompanyTestConfigResponse(BaseModel):
    is_open: bool
    source: str # working_hours, holiday, override
    action: str # connect, voicemail, hangup

class CompanyCacheInvalidateRequest(BaseModel):
    company_id: UUID
    keys: List[str] # ["config", "working_hours", "profile", "settings"]

class CompanyConfigVersionResponse(BaseModel):
    version: int
    updated_at: datetime
    updated_by: Optional[str] = None
