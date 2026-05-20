# Admin Panel Schemas

from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime


# Admin Authentication
class AdminLoginSchema(BaseModel):
    email: EmailStr
    password: str

class AdminResponse(BaseModel):
    id: UUID
    email: EmailStr
    first_name: str
    last_name: Optional[str]
    is_active: bool
    is_super_admin: bool
    created_at: datetime
    last_login: Optional[datetime]

# Company Overview for Admin
class CompanyOverview(BaseModel):
    id: UUID
    name: str
    slug: str
    sector: Optional[str]
    total_call_minutes: float
    plan_expiry_date: Optional[datetime]
    ai_agent_performance: Dict[str, Any]
    lead_conversion_rate: float
    status: str
    created_at: datetime

class AdminDashboardResponse(BaseModel):
    total_companies: int
    active_companies: int
    total_call_minutes_today: float
    total_leads_generated_today: int
    companies: List[CompanyOverview]

# Company Profile Setup
class CompanyProfileCreateSchema(BaseModel):
    company_name: str
    address: Optional[str]
    about: Optional[str]
    sector: str  # loans, credit, edutech, others
    website: Optional[str]
    phone: Optional[str]
    email: Optional[str]

class CompanyRulesSchema(BaseModel):
    rules_regulations: Dict[str, Any]
    offers: List[Dict[str, Any]]
    plans: List[Dict[str, Any]]

class CompanyProfileUpdateSchema(BaseModel):
    address: Optional[str]
    about: Optional[str]
    sector: Optional[str]
    website: Optional[str]
    phone: Optional[str]
    email: Optional[str]
    rules_regulations: Optional[Dict[str, Any]]
    offers: Optional[List[Dict[str, Any]]]
    plans: Optional[List[Dict[str, Any]]]

class CompanyProfileResponse(BaseModel):
    id: UUID
    company_id: UUID
    company_name: str
    address: Optional[str]
    about: Optional[str]
    sector: str
    website: Optional[str]
    phone: Optional[str]
    email: Optional[str]
    rules_regulations: Optional[Dict[str, Any]]
    offers: Optional[List[Dict[str, Any]]]
    plans: Optional[List[Dict[str, Any]]]
    is_profile_complete: bool
    setup_completed_at: Optional[datetime]

# Customer Management
class CompanyCustomerCreateSchema(BaseModel):
    first_name: str
    last_name: Optional[str]
    email: Optional[EmailStr]
    phone: str
    alternate_phone: Optional[str]
    address: Optional[str]
    city: Optional[str]
    state: Optional[str]
    country: Optional[str]
    pincode: Optional[str]
    source: Optional[str]
    tags: Optional[List[str]]

class CompanyCustomerUpdateSchema(BaseModel):
    first_name: Optional[str]
    last_name: Optional[str]
    email: Optional[EmailStr]
    phone: Optional[str]
    alternate_phone: Optional[str]
    address: Optional[str]
    city: Optional[str]
    state: Optional[str]
    country: Optional[str]
    pincode: Optional[str]
    source: Optional[str]
    tags: Optional[List[str]]
    lead_status: Optional[str]
    lead_score: Optional[int]

class CompanyCustomerResponse(BaseModel):
    id: UUID
    company_id: UUID
    first_name: str
    last_name: Optional[str]
    email: Optional[EmailStr]
    phone: str
    alternate_phone: Optional[str]
    address: Optional[str]
    city: Optional[str]
    state: Optional[str]
    country: Optional[str]
    pincode: Optional[str]
    is_active: bool
    source: Optional[str]
    tags: Optional[List[str]]
    lead_status: str
    lead_score: int
    created_at: datetime
    updated_at: datetime

# AI Call Logs
class AICallLogResponse(BaseModel):
    id: UUID
    company_id: UUID
    customer_id: UUID
    call_sid: Optional[str]
    direction: str
    phone_number: str
    status: str
    duration_seconds: float
    talk_time_seconds: float
    ai_agent_id: Optional[UUID]
    ai_confidence_score: Optional[float]
    ai_sentiment_score: Optional[float]
    customer_interest_level: Optional[str]
    customer_response: Optional[str]
    follow_up_required: bool
    follow_up_date: Optional[datetime]
    lead_status: str
    conversion_probability: Optional[float]
    rejection_reason: Optional[str]
    rejection_category: Optional[str]
    rejection_details: Optional[str]
    documents_required: Optional[Dict[str, Any]]
    documents_uploaded: Optional[Dict[str, Any]]
    documents_verified: bool
    verification_notes: Optional[str]
    call_recording_url: Optional[str]
    transcript: Optional[str]
    ai_notes: Optional[str]
    started_at: Optional[datetime]
    answered_at: Optional[datetime]
    ended_at: Optional[datetime]
    created_at: datetime

# Daily Reports
class DailyReportResponse(BaseModel):
    id: UUID
    company_id: UUID
    report_date: datetime
    total_calls: int
    inbound_calls: int
    outbound_calls: int
    answered_calls: int
    completed_calls: int
    failed_calls: int
    busy_calls: int
    no_answer_calls: int
    total_talk_time_seconds: float
    average_call_duration: float
    leads_generated: int
    leads_qualified: int
    leads_converted: int
    leads_rejected: int
    ai_confidence_avg: Optional[float]
    ai_sentiment_avg: Optional[float]
    conversion_rate: float
    rejection_reasons: Optional[Dict[str, Any]]
    created_at: datetime

# Subscription Management
class SubscriptionCreateSchema(BaseModel):
    plan_name: str
    plan_type: str  # 8_hours, 12_hours, 24_hours, custom
    monthly_call_minutes: int
    concurrent_calls: int
    ai_agents_limit: int
    monthly_price: float
    currency: str = "USD"
    billing_cycle: str = "monthly"
    auto_renew: bool = True

class SubscriptionResponse(BaseModel):
    id: UUID
    company_id: UUID
    plan_name: str
    plan_type: str
    monthly_call_minutes: int
    concurrent_calls: int
    ai_agents_limit: int
    monthly_price: float
    currency: str
    billing_cycle: str
    next_billing_date: Optional[datetime]
    auto_renew: bool
    used_minutes: float
    used_calls: int
    current_period_start: datetime
    current_period_end: Optional[datetime]
    status: str
    activated_at: Optional[datetime]
    expired_at: Optional[datetime]
    cancelled_at: Optional[datetime]

# CRM Integration
class CRMIntegrationCreateSchema(BaseModel):
    crm_provider: str  # salesforce, zoho, hubspot, etc.
    crm_name: str
    api_key: Optional[str]
    api_secret: Optional[str]
    base_url: Optional[str]
    sync_settings: Optional[Dict[str, Any]]

class CRMIntegrationResponse(BaseModel):
    id: UUID
    company_id: UUID
    crm_provider: str
    crm_name: str
    base_url: Optional[str]
    is_active: bool
    last_sync_at: Optional[datetime]
    sync_status: Optional[str]
    created_at: datetime

# Analytics Filters
class AnalyticsFilterSchema(BaseModel):
    start_date: Optional[datetime]
    end_date: Optional[datetime]
    period: Optional[str]  # day, week, month, year
    lead_status: Optional[str]
    call_direction: Optional[str]
    rejection_category: Optional[str]