from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, EmailStr, HttpUrl, Field
from app.models.company import CompanyTypeEnum, BusinessTypeEnum, SubscriptionPlanEnum, VoiceProviderEnum, VoiceGenderEnum

# --- BASE & CORE SCHEMAS ---

class CompanyBaseSchema(BaseModel):
    company_name: str
    company_slug: str
    company_logo_url: Optional[str] = None
    company_type: CompanyTypeEnum = CompanyTypeEnum.STARTUP
    business_type: BusinessTypeEnum = BusinessTypeEnum.LOAN
    subscription_plan: SubscriptionPlanEnum = SubscriptionPlanEnum.FREE
    support_email: EmailStr
    support_phone: str
    billing_email: Optional[EmailStr] = None
    billing_phone: Optional[str] = None
    website_url: Optional[str] = None
    industry_category: Optional[str] = None
    tax_number: Optional[str] = None
    gst_number: Optional[str] = None
    company_address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: str = "India"
    timezone: str = "Asia/Kolkata"
    currency: str = "INR"
    date_format: str = "DD-MM-YYYY"
    time_format: str = "24H"
    preferred_language: str = "en"
    default_voice_language: str = "en"
    allowed_concurrent_calls: int = 5
    max_agents: int = 10
    max_sip_numbers: int = 5
    max_monthly_minutes: int = 10000
    max_storage_gb: int = 50

class CompanyCreateSchema(CompanyBaseSchema):
    pass

class CompanyUpdateSchema(BaseModel):
    company_name: Optional[str] = None
    subscription_plan: Optional[SubscriptionPlanEnum] = None
    allowed_concurrent_calls: Optional[int] = None
    preferred_language: Optional[str] = None
    timezone: Optional[str] = None
    is_active: Optional[bool] = None

class CompanyResponseSchema(CompanyBaseSchema):
    id: UUID
    onboarding_completed: bool
    onboarding_step: int
    is_active: bool
    is_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True

class CompanyListResponseSchema(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[Dict[str, Any]]

# --- SETTINGS & VOICE ---

class CompanySettingsSchema(BaseModel):
    enable_call_recording: bool = True
    enable_call_transcription: bool = True
    enable_sentiment_analysis: bool = True
    enable_human_escalation: bool = True
    enable_whatsapp_fallback: bool = True
    enable_sms_fallback: bool = False
    enable_email_notifications: bool = True
    enable_call_summary: bool = True
    enable_auto_retry: bool = True
    default_llm_model: str = "gpt-4o-mini"
    fallback_llm_model: str = "claude-haiku"
    default_tts_provider: str = "elevenlabs"
    fallback_tts_provider: str = "google"
    max_call_duration_seconds: int = 1800
    max_queue_wait_time_seconds: int = 60

class CompanyVoiceSettingsSchema(BaseModel):
    voice_provider: VoiceProviderEnum = VoiceProviderEnum.ELEVENLABS
    voice_id: str
    voice_name: Optional[str] = None
    voice_gender: VoiceGenderEnum = VoiceGenderEnum.NEUTRAL
    voice_language: str = "en"
    speaking_speed: float = 1.0
    pitch_level: float = 1.0
    stability: int = 50
    similarity_boost: int = 50
    fallback_voice_provider: str = "google"
    fallback_voice_id: Optional[str] = None
    greeting_voice_enabled: bool = True
    emotion_tone: str = "neutral"
    background_noise_reduction: bool = True

# --- OPERATIONS ---

class WorkingHourSchema(BaseModel):
    day_of_week: int = Field(ge=0, le=6)
    start_time: str
    end_time: str
    break_start_time: Optional[str] = None
    break_end_time: Optional[str] = None
    holiday_mode: bool = False
    holiday_message: Optional[str] = ""
    weekend_support_enabled: bool = False
    is_open: bool = True

class LanguageSchema(BaseModel):
    language_code: str
    language_name: str
    is_primary: bool = False
    is_active: bool = True

class FeatureFlagSchema(BaseModel):
    feature_name: str
    is_enabled: bool

# --- ADVANCED & UTILITY ---

class CompanyUsageSchema(BaseModel):
    today_calls: int
    today_minutes: int
    today_tokens: int
    monthly_calls: int
    monthly_minutes: int
    monthly_tokens: int
    storage_used_gb: float
    active_calls: int

class AuditLogSchema(BaseModel):
    action: str
    performed_by: str
    old_value: Optional[Dict[str, Any]] = None
    new_value: Optional[Dict[str, Any]] = None
    timestamp: datetime

class CompanyHealthSchema(BaseModel):
    company_id: UUID
    redis: str
    postgres: str
    sip: str
    llm: str
    tts: str
    stt: str
    active_calls: int
    failed_calls: int
    queue_depth: int
    is_system_healthy: bool

class KillSwitchSchema(BaseModel):
    enabled: bool
    reason: Optional[str] = None

class RateLimitSchema(BaseModel):
    requests_per_minute: int
    requests_per_hour: int
    calls_per_day: int

class MiddlewareDebugSchema(BaseModel):
    request_id: str
    tenant_id: str
    company_id: str
    company_context_loaded: bool
    rate_limit_checked: bool
    kill_switch_checked: bool

class CacheVersionSchema(BaseModel):
    profile_version: int
    settings_version: int
    voice_version: int
    language_version: int
    working_hours_version: int

# --- DETAILED MONITORING (Steps 41-47) ---

class ServiceHealthSchema(BaseModel):
    service: str
    status: str
    latency_ms: int
    memory_usage_percent: Optional[float] = None
    connected_clients: Optional[int] = None
    active_connections: Optional[int] = None
    read_replica_status: Optional[str] = None
    primary_model: Optional[str] = None
    fallback_model: Optional[str] = None
    provider: Optional[str] = None
    fallback_provider: Optional[str] = None
    primary_provider: Optional[str] = None
    secondary_provider: Optional[str] = None
    active_channels: Optional[int] = None
    active_queries: Optional[int] = None

# --- LIVE TELEMETRY (Steps 48-60) ---

class ConcurrencyStatusSchema(BaseModel):
    active_calls: int
    allowed_concurrent_calls: int
    remaining_slots: int

class QueueTelemetrySchema(BaseModel):
    call_queue_depth: int
    retry_queue_depth: int
    dead_letter_queue_depth: int
    average_wait_time_seconds: int

class WorkerSummarySchema(BaseModel):
    stt_workers: int
    tts_workers: int
    llm_workers: int
    healthy_workers: int
    failed_workers: int

class BillingStatusSchema(BaseModel):
    status: str
    last_payment_date: Optional[str] = None
    next_due_date: Optional[str] = None
    outstanding_amount: float = 0.0

class SubscriptionDetailsSchema(BaseModel):
    subscription_plan: str
    allowed_concurrent_calls: int
    max_agents: int
    max_sip_numbers: int
    max_monthly_minutes: int
    max_storage_gb: int
    billing_cycle: str
    renewal_date: str

class CacheDiagnosticSchema(BaseModel):
    profile_cached: bool
    settings_cached: bool
    languages_cached: bool
    working_hours_cached: bool
    voice_settings_cached: bool
    cache_hit_rate: float

class RedisKeysSchema(BaseModel):
    keys: List[str]

class RedisMemorySchema(BaseModel):
    memory_usage_mb: int
    memory_usage_percent: int
    eviction_policy: str
    connected_clients: int

class UsageHistoryItem(BaseModel):
    date: str
    calls: int
    minutes: int
    tokens: int

class UsageHistorySchema(BaseModel):
    items: List[UsageHistoryItem]

class EventItem(BaseModel):
    event_type: str
    call_session_id: Optional[str] = None
    timestamp: datetime

class EventStreamSchema(BaseModel):
    items: List[EventItem]

class WebhookEventItem(BaseModel):
    event_type: str
    webhook_url: str
    status: str
    response_code: int
    timestamp: datetime

class WebhookEventStreamSchema(BaseModel):
    items: List[WebhookEventItem]

class SystemSummarySchema(BaseModel):
    company_name: str
    subscription_plan: str
    active_calls: int
    today_calls: int
    queue_depth: int
    workers_healthy: int
    kill_switch_enabled: bool
    redis_status: str
    postgres_status: str
    sip_status: str
    llm_status: str

# --- ADVANCED ANALYTICS (Steps 76-90) ---

class LanguageAnalyticsItem(BaseModel):
    language_code: str
    language_name: str
    calls: int

class LanguageAnalyticsSchema(BaseModel):
    items: List[LanguageAnalyticsItem]

class HourlyDistributionSchema(BaseModel):
    items: List[Dict[str, Any]]

class VoiceUsageItem(BaseModel):
    voice_provider: str
    requests: int
    average_latency_ms: int

class VoiceUsageSchema(BaseModel):
    items: List[VoiceUsageItem]

class FallbackUsageSchema(BaseModel):
    llm_fallback_count: int
    tts_fallback_count: int
    sip_failover_count: int

class RetrySummarySchema(BaseModel):
    stt_retries: int
    tts_retries: int
    llm_retries: int
    webhook_retries: int

class DeadLetterSummarySchema(BaseModel):
    stt_dlq: int
    tts_dlq: int
    llm_dlq: int
    webhook_dlq: int

class ReplicationStatusSchema(BaseModel):
    primary_status: str
    replica_status: str
    replication_lag_ms: int

class RedisClusterStatusSchema(BaseModel):
    cluster_enabled: bool
    total_nodes: int
    healthy_nodes: int

class ApiRequestSummarySchema(BaseModel):
    requests_today: int
    requests_last_hour: int
    rate_limit_hits: int
    average_response_time_ms: int

class MiddlewareSummarySchema(BaseModel):
    request_id_middleware: bool
    tenant_validation_middleware: bool
    company_context_middleware: bool
    rate_limit_middleware: bool
    audit_log_middleware: bool
    kill_switch_middleware: bool

class OnboardingStatusSchema(BaseModel):
    onboarding_completed: bool
    onboarding_step: int
    next_step: str

    default_voice_language: str

# --- ADVANCED BUSINESS INSIGHTS (Steps 61-75) ---

class CampaignSummarySchema(BaseModel):
    total_campaigns: int
    active_campaigns: int
    total_outbound_calls: int
    conversion_rate: float

class QualityMetricsSchema(BaseModel):
    average_sentiment_score: float
    resolution_rate: float
    average_handle_time_seconds: int
    abandonment_rate: float

class ConnectivityStatusSchema(BaseModel):
    sms_provider_status: str
    smtp_server_status: str
    whatsapp_api_status: str
    webhook_delivery_rate: float

class WhitelistSchema(BaseModel):
    ips: List[str]

class ComplianceStatusSchema(BaseModel):
    gdpr_compliant: bool
    audit_frequency_days: int
    redaction_enabled: bool
    data_retention_days: int

class HolidayModeSchema(BaseModel):
    holiday_mode: bool
    holiday_message: str

class SuccessResponseSchema(BaseModel):
    success: bool = True
    message: str
