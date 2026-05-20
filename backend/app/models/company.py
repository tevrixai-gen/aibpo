# models/company.py

import enum
import uuid
from datetime import time, datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Index,
    Time,
    JSON
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, validates
from sqlalchemy.types import TypeDecorator, Enum as SQLEnum

from app.db.base import Base


class NormalizedEnum(TypeDecorator):
    """Ensures Enum values are always normalized to match the DB casing before roundtrip."""
    impl = SQLEnum
    cache_ok = True

    def __init__(self, enum_class, **kwargs):
        super().__init__(enum_class, **kwargs)
        self.enum_class = enum_class

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        
        # Standardize to lowercase/underscored
        if isinstance(value, str):
            val = value.lower().replace(" ", "_")
        elif isinstance(value, enum.Enum):
            val = value.value.lower().replace(" ", "_")
        else:
            return value

        # Mapping for the mixed-case DB entries
        # If it's one of the uppercase legacy values, return it as uppercase
        if val in ["startup", "sme", "enterprise"]:
            return val.upper()
        
        return val


class CompanyTypeEnum(str, enum.Enum):
    STARTUP = "startup"
    SME = "sme"
    ENTERPRISE = "enterprise"
    BPO = "bpo"
    CALL_CENTER = "call_center"
    SAAS = "saas"


class BusinessTypeEnum(str, enum.Enum):
    LOAN = "loan"
    INSURANCE = "insurance"
    EDTECH = "edtech"
    ECOMMERCE = "ecommerce"
    HEALTHCARE = "healthcare"
    TELECOM = "telecom"
    CREDIT_CARD = "credit_card"
    CUSTOMER_SUPPORT = "customer_support"
    REAL_ESTATE = "real_estate"
    FINANCE = "finance"


class SubscriptionPlanEnum(str, enum.Enum):
    FREE = "free"
    BASIC = "basic"
    PRO = "pro"
    ENTERPRISE = "enterprise"
    HOURS_8 = "8_hours"
    HOURS_12 = "12_hours"
    HOURS_24 = "24_hours"
    CUSTOM = "custom"


class VoiceProviderEnum(str, enum.Enum):
    ELEVENLABS = "elevenlabs"
    AZURE = "azure"
    GOOGLE = "google"
    AMAZON_POLLY = "amazon_polly"


class VoiceGenderEnum(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"
    NEUTRAL = "neutral"


class Company(Base):
    __tablename__ = "companies"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)

    company_name = Column(String(255), nullable=False, index=True)
    company_slug = Column(String(255), nullable=False, unique=True, index=True)

    company_logo_url = Column(Text, nullable=True)
    company_type = Column(NormalizedEnum(CompanyTypeEnum), nullable=False)

    business_type = Column(NormalizedEnum(BusinessTypeEnum), nullable=False, index=True)
    subscription_plan = Column(NormalizedEnum(SubscriptionPlanEnum), nullable=False, default=SubscriptionPlanEnum.FREE, index=True)
    # models/company.py missing additional fields

    website_url = Column(String(255), nullable=True)
    industry_category = Column(String(100), nullable=True)

    tax_number = Column(String(100), nullable=True)
    gst_number = Column(String(100), nullable=True)

    billing_email = Column(String(255), nullable=True)
    billing_phone = Column(String(50), nullable=True)

    company_address = Column(Text, nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    postal_code = Column(String(20), nullable=True)

    currency = Column(String(20), default="INR")
    date_format = Column(String(50), default="DD-MM-YYYY")  
    time_format = Column(String(20), default="24H")

    default_voice_language = Column(String(20), default="en")

    max_agents = Column(Integer, default=10)
    max_campaigns = Column(Integer, default=5)
    max_sip_numbers = Column(Integer, default=5)
    max_monthly_minutes = Column(Integer, default=10000)
    max_calls_per_day = Column(Integer, default=1000)
    max_ai_requests_per_day = Column(Integer, default=500)
    max_storage_gb = Column(Integer, default=50)

    onboarding_completed = Column(Boolean, default=False)
    onboarding_step = Column(Integer, default=1)

    last_login_at = Column(DateTime, nullable=True)
    
    # FAANG Upgrade: Identity locking
    # Prevents sensitive changes after initial setup without elevated privileges
    is_identity_locked = Column(Boolean, default=False, nullable=False)
    identity_locked_at = Column(DateTime, nullable=True)


    support_email = Column(String(255), nullable=False, index=True)
    support_phone = Column(String(50), nullable=False)

    country = Column(String(100), nullable=False, index=True)
    timezone = Column(String(100), nullable=False, default="Asia/Kolkata", index=True)

    preferred_language = Column(String(20), nullable=False, default="en")
    allowed_concurrent_calls = Column(Integer, nullable=False, default=5)

    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    
    # FAANG Upgrade: Financial Layer
    credit_balance = Column(Integer, default=0, nullable=False) # In smallest currency unit (e.g. paise/cents)
    credit_limit = Column(Integer, default=0, nullable=False)
    
    # FAANG Upgrade: Onboarding Flow
    verification_status = Column(String(50), default="pending", nullable=False) # pending, approved, rejected

    metadata_json = Column(JSON, nullable=True)
    rate_limits_json = Column(JSON, nullable=True) # FAANG: Custom limits per tenant

    # FIX 5: Versioning — incremented on every profile update
    # Enables audit trails, rollback, and cache-busting by version
    profile_version = Column(Integer, default=1, nullable=False)

    # Tracks the object_key (not raw URL) for the company logo stored in MinIO.
    # The readable URL is always derived at runtime via FileStorageService.resolve_logo_url()
    company_logo_object_key = Column(Text, nullable=True)

    # Knowledge Base Staged Pipeline
    active_kb_version_id = Column(UUID(as_uuid=True), ForeignKey("kb_versions.id", ondelete="SET NULL"), nullable=True)

    # Workspace Activation Flow
    # readiness_score is 0-100 calculated from completed steps
    readiness_score = Column(Integer, default=0, nullable=False)
    # workspace_status: draft, ready, deploying, live
    workspace_status = Column(String(50), default="draft", nullable=False)
    
    # Track completion of individual activation steps
    # Steps: identity, domain, knowledge, compliance, voice, sandbox, deployment
    activation_progress = Column(JSON, default=dict, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    settings = relationship("CompanySettings", back_populates="company", uselist=False, lazy="selectin")
    working_hours = relationship("CompanyWorkingHours", back_populates="company", lazy="selectin")
    languages = relationship("CompanyLanguage", back_populates="company", lazy="selectin")
    voice_settings = relationship("CompanyVoiceSettings", back_populates="company", uselist=False, lazy="selectin")
    active_kb_version = relationship("KnowledgeBaseVersion", foreign_keys=[active_kb_version_id], post_update=True)

    __table_args__ = (
        Index("idx_company_tenant_business", "tenant_id", "business_type"),
        Index("idx_company_country_timezone", "country", "timezone"),
    )


class CompanySettings(Base):
    __tablename__ = "company_settings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, unique=True)

    enable_call_recording = Column(Boolean, default=True, nullable=False)
    enable_call_transcription = Column(Boolean, default=True, nullable=False)
    enable_sentiment_analysis = Column(Boolean, default=True, nullable=False)
    enable_human_escalation = Column(Boolean, default=True, nullable=False)
    enable_whatsapp_fallback = Column(Boolean, default=False, nullable=False)
    enable_sms_fallback = Column(Boolean, default=False, nullable=False)

    max_call_duration_seconds = Column(Integer, default=1800, nullable=False)
    idle_timeout_seconds = Column(Integer, default=20, nullable=False)
    retry_attempts = Column(Integer, default=2, nullable=False)

    # Missing production fields
    enable_email_notifications = Column(Boolean, default=True)
    enable_call_summary = Column(Boolean, default=True)
    enable_auto_retry = Column(Boolean, default=True)
    enable_call_recording_download = Column(Boolean, default=True)
    enable_transcript_download = Column(Boolean, default=True)
    enable_agent_performance_tracking = Column(Boolean, default=True)
    enable_real_time_dashboard = Column(Boolean, default=True)

    branding_color = Column(String(20), nullable=True)
    terms_url = Column(String(255), nullable=True)
    privacy_policy_url = Column(String(255), nullable=True)
    notification_email = Column(String(255), nullable=True)

    default_retry_delay_seconds = Column(Integer, default=5)
    max_queue_wait_time_seconds = Column(Integer, default=60)

    default_llm_model = Column(String(100), default="gpt-4o-mini")
    fallback_llm_model = Column(String(100), default="claude-haiku")

    default_tts_provider = Column(String(100), default="elevenlabs")
    fallback_tts_provider = Column(String(100), default="google")
    
    # FAANG Upgrade: Observability & Control
    features_json = Column(JSON, nullable=True)
    webhooks_json = Column(JSON, nullable=True)

    # FIX 5: Versioning on settings — track config drift
    settings_version = Column(Integer, default=1, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    company = relationship("Company", back_populates="settings")

    __table_args__ = (
        Index("idx_company_settings_company_id", "company_id"),
    )


class CompanyWorkingHours(Base):
    __tablename__ = "company_working_hours"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)

    day_of_week = Column(Integer, nullable=False)  # 0=Monday, 6=Sunday
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)

    is_open = Column(Boolean, default=True, nullable=False)
    
    break_start_time = Column(Time, nullable=True)
    break_end_time = Column(Time, nullable=True)
    
    holiday_mode = Column(Boolean, default=False)
    holiday_message = Column(Text, nullable=True)
    
    weekend_support_enabled = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    company = relationship("Company", back_populates="working_hours")

    __table_args__ = (
        UniqueConstraint("company_id", "day_of_week", name="uq_company_day"),
        Index("idx_company_working_hours_company_day", "company_id", "day_of_week"),
    )


class CompanyLanguage(Base):
    __tablename__ = "company_languages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)

    language_code = Column(String(10), nullable=False)
    language_name = Column(String(100), nullable=False)

    is_primary = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    company = relationship("Company", back_populates="languages")

    __table_args__ = (
        UniqueConstraint("company_id", "language_code", name="uq_company_language"),
        Index("idx_company_language_company", "company_id"),
        Index("idx_company_language_code", "language_code"),
    )


class CompanySubscriptionPlan(Base):
    __tablename__ = "company_subscription_plans"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    plan_name = Column(NormalizedEnum(SubscriptionPlanEnum), nullable=False, unique=True)
    max_agents = Column(Integer, nullable=False)
    max_concurrent_calls = Column(Integer, nullable=False)
    max_monthly_minutes = Column(Integer, nullable=False)
    max_storage_gb = Column(Integer, nullable=False)
    max_sip_numbers = Column(Integer, nullable=False)

    allow_premium_models = Column(Boolean, default=False, nullable=False)
    allow_custom_voice = Column(Boolean, default=False, nullable=False)
    allow_multi_language = Column(Boolean, default=False, nullable=False)
    allow_priority_support = Column(Boolean, default=False, nullable=False)

    monthly_price = Column(Integer, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class CompanyVoiceSettings(Base):
    __tablename__ = "company_voice_settings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, unique=True)

    voice_provider = Column(NormalizedEnum(VoiceProviderEnum), nullable=False, default=VoiceProviderEnum.ELEVENLABS)
    voice_id = Column(String(255), nullable=True)
    voice_name = Column(String(255), nullable=True)

    voice_gender = Column(NormalizedEnum(VoiceGenderEnum), nullable=False, default=VoiceGenderEnum.NEUTRAL)

    speaking_speed = Column(Integer, default=1, nullable=False)
    pitch_level = Column(Integer, default=1, nullable=False)
    stability = Column(Integer, default=50, nullable=False)
    similarity_boost = Column(Integer, default=50, nullable=False)

    # Missing production voice fields
    fallback_voice_provider = Column(String(100), nullable=True)
    fallback_voice_id = Column(String(255), nullable=True)
    greeting_voice_enabled = Column(Boolean, default=True)
    emotion_tone = Column(String(100), default="neutral")
    background_noise_reduction = Column(Boolean, default=True)
    voice_language = Column(String(20), default="en")

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    company = relationship("Company", back_populates="voice_settings")

    __table_args__ = (
        Index("idx_company_voice_company_id", "company_id"),
    )
