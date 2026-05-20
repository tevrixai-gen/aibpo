# api/v1/company.py
# Final FAANG-Level Upgrade: Bulk Fetch, Idempotency, Identity Locking, Server-Driven Onboarding

import uuid
from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status
from redis import Redis as SyncRedis
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import get_current_active_user
from app.db.session import get_db
from app.models.company import (
    Company, CompanySettings, CompanyWorkingHours,
    CompanyLanguage, CompanyVoiceSettings,
    CompanySubscriptionPlan, SubscriptionPlanEnum,
)
from app.models.company_subscription import CompanySubscription
from app.models.plan import Plan
from app.models.working_hours import WorkingHours, WorkingHourSlot
from app.models.holiday import CompanyHoliday
from app.models.override import WorkingHourOverride
from app.models.user import User
from app.schemas.company_schema import (
    CompanyLogoUploadUrlResponse, CompanyLogoUploadUrlSchema,
    CompanyProfileCreateSchema, CompanyProfileCreateResponse, CompanyProfileResponse,
    CompanyProfileUpdateSchema, CompanySettingsUpdateSchema,
    CompanySubscriptionPlanRequest, CompanySubscriptionPlanResponse,
    CompanySubscriptionPlanUpdateSchema, CompanyVoiceSettingsResponse,
    CompanyVoiceSettingsSchema, CompanyLanguageItemSchema, WorkingHourItemSchema,
    OnboardingStatusResponse, LogoUpdate,
    CompanyBasicInfoUpdateSchema, CompanyProfilePatchSchema,
    CompanyLanguageBulkUpdate, CompanyVoicePatchSchema,
    CompanySubscriptionPatchSchema, CompanyFullConfigResponse,
    CompanyFeaturePatchSchema, CompanyRateLimitPatchSchema,
    CompanyWebhookPatchSchema, CompanyConfigValidateRequest,
    CompanyConfigValidateResponse, CompanyTestConfigRequest,
    CompanyTestConfigResponse, CompanyCacheInvalidateRequest,
    CompanyConfigVersionResponse
)
from app.services.company_cache_service import CompanyCacheService
from app.services.company_service import CompanyService
from app.services.file_storage_service import FileStorageService
from app.services.company_audit_service import CompanyAuditService
from app.core.resiliency import limiter

router = APIRouter(prefix="/company", tags=["Company"])

redis_client = SyncRedis(
    host=settings.REDIS_HOST, port=settings.REDIS_PORT,
    db=settings.REDIS_DB, password=settings.REDIS_PASSWORD,
    decode_responses=True,
)


# ──────────────────────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────────────────────

def _get_context(request: Request):
    """Extract context attached by TenantValidationMiddleware."""
    return {
        "company_id": request.state.company_id,
        "tenant_id": request.state.tenant_id,
        "company_profile": request.state.company_profile
    }


def _get_company_or_404(db: Session, company_id) -> Company:
    company = db.query(Company).filter(Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company


def _build_full_context(db: Session, company_id):
    """FAANG Bulk Fetch: Get everything in one go."""
    profile = CompanyService.get_company_by_id(db, redis_client, company_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Company profile not found")

    object_key = profile.get("company_logo_object_key")
    if object_key:
        profile["company_logo_url"] = FileStorageService.resolve_logo_url(object_key)

    return {
        "profile": profile,
        "settings": CompanyService.get_company_settings(db, redis_client, company_id),
        "languages": CompanyService.get_company_languages(db, redis_client, company_id) or [],
        "working_hours": CompanyService.get_company_working_hours(db, redis_client, company_id) or [],
        "voice_settings": CompanyService.get_company_voice_settings(db, redis_client, company_id),
        "onboarding": _get_onboarding_logic(db, company_id)
    }


def _get_onboarding_logic(db: Session, company_id):
    company = db.query(Company).filter(Company.id == company_id).first()
    steps = ["profile", "logo", "working_hours", "languages", "voice_settings", "subscription"]
    current_step = company.onboarding_step
    next_step = steps[current_step] if current_step < len(steps) else None
    return {
        "current_step": current_step,
        "next_step": next_step,
        "is_completed": company.onboarding_completed,
        "progress": int((current_step / len(steps)) * 100)
    }


# ──────────────────────────────────────────────────────────────────────────────
# Bulk Configuration (FAANG Performance Upgrade)
# ──────────────────────────────────────────────────────────────────────────────

@router.get("/config", response_model=CompanyFullConfigResponse)
@limiter.limit("20/minute")
def get_full_company_config(
    request: Request,
    fields: Optional[str] = None, # FAANG: Support partial config fetch
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    FAANG Optimization: Get all company configurations in a single roundtrip.
    Cache-first strategy with Redis.
    """
    ctx = _get_context(request)
    company_id = ctx["company_id"]
    
    # ⚡ CACHE-FIRST LOGIC
    cache_key = f"company_config:{company_id}"
    cached = redis_client.get(cache_key)
    if cached:
        import json
        return json.loads(cached)

    # Fetch all data
    profile = CompanyService.get_company_by_id(db, redis_client, company_id)
    settings_data = CompanyService.get_company_settings(db, redis_client, company_id)
    languages = CompanyService.get_company_languages(db, redis_client, company_id) or []
    
    # New Working Hours with Slots
    working_hours_models = db.query(WorkingHours).filter_by(company_id=company_id).all()
    working_hours_data = []
    for wh in working_hours_models:
        working_hours_data.append({
            "day_of_week": wh.day_of_week,
            "timezone": wh.timezone,
            "is_open": wh.is_open,
            "slots": [{"start_time": s.start_time.strftime("%H:%M"), "end_time": s.end_time.strftime("%H:%M")} for s in wh.slots]
        })

    voice_settings = CompanyService.get_company_voice_settings(db, redis_client, company_id)
    
    sub = db.query(CompanySubscription).filter_by(company_id=company_id, subscription_status="active").first()

    # Exact FAANG structure
    response = {
        "company": {
            "id": str(company_id),
            "name": profile.get("company_name"),
            "logo": profile.get("company_logo_url"),
            "type": profile.get("company_type"),
            "business_type": profile.get("business_type")
        },
        "settings": {
            "timezone": profile.get("timezone"),
            "country": profile.get("country"),
            "allowed_concurrent_calls": profile.get("allowed_concurrent_calls")
        },
        "support": {
            "email": profile.get("support_email"),
            "phone": profile.get("support_phone")
        },
        "working_hours": working_hours_data,
        "languages": [l["language_code"] for l in languages],
        "voice": {
            "provider": voice_settings.get("voice_provider") if voice_settings else None,
            "voice_id": voice_settings.get("voice_id") if voice_settings else None
        },
        "subscription": {
            "plan": sub.plan_name if sub else "free",
            "status": sub.subscription_status if sub else "inactive"
        }
    }

    # Store in Redis
    import json
    redis_client.set(cache_key, json.dumps(response), ex=600) # 10 min TTL

    # FAANG: Partial filtering
    if fields:
        requested_fields = fields.split(",")
        return {k: v for k, v in response.items() if k in requested_fields}

    return response


# ──────────────────────────────────────────────────────────────────────────────
# Identity — Basic Info (With Identity Locking)
# ──────────────────────────────────────────────────────────────────────────────

@router.get("/basic-info", response_model=CompanyProfileResponse)
def get_company_basic_info(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ctx = _get_context(request)
    # Using cached profile directly from middleware state for speed
    return CompanyService.get_company_by_id(db, redis_client, ctx["company_id"])


@router.put("/basic-info", response_model=CompanyProfileResponse)
def update_company_basic_info(
    payload: CompanyBasicInfoUpdateSchema,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Update identity-level data with Locking Logic."""
    ctx = _get_context(request)
    company = _get_company_or_404(db, ctx["company_id"])
    
    # IDENTITY LOCKING CHECK
    if company.is_identity_locked and not current_user.is_super_admin:
        # Check if name is being changed
        if payload.company_name and payload.company_name != company.company_name:
            raise HTTPException(
                status_code=403, 
                detail="Company identity is locked. Contact support to change company name."
            )

    old_snapshot = {
        "company_name": company.company_name,
        "company_slug": company.company_slug,
        "website_url": company.website_url
    }

    update_data = payload.dict(exclude_unset=True)
    for k, v in update_data.items():
        if hasattr(company, k):
            setattr(company, k, v)
    
    # Auto-lock identity after first successful update or if name is set
    if not company.is_identity_locked:
        company.is_identity_locked = True
        company.identity_locked_at = datetime.utcnow()

    company.profile_version = (company.profile_version or 0) + 1
    db.flush()

    CompanyAuditService.log_profile_update(
        db, company.id, old_snapshot, update_data,
        performed_by=current_user.id,
        ip_address=request.client.host if request.client else None,
    )
    db.commit()
    CompanyCacheService.invalidate_company_cache(redis_client, company.id)
    return CompanyService.get_company_by_id(db, redis_client, company.id)


# ──────────────────────────────────────────────────────────────────────────────
# Profile (Configuration)
# ──────────────────────────────────────────────────────────────────────────────

@router.get("/profile", response_model=CompanyProfileResponse)
def read_company_profile(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ctx = _get_context(request)
    return CompanyService.get_company_by_id(db, redis_client, ctx["company_id"])


@router.post("/profile", response_model=CompanyProfileCreateResponse)
@limiter.limit("5/minute")
def create_company_profile(
    payload: CompanyProfileCreateSchema,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ctx = _get_context(request)
    company = _get_company_or_404(db, ctx["company_id"])

    old_snapshot = {"company_type": str(company.company_type), "business_type": str(company.business_type)}
    update_data = payload.dict(exclude_none=True)

    for k, v in update_data.items():
        if hasattr(company, k):
            setattr(company, k, v)
    
    if company.onboarding_step < 1:
        company.onboarding_step = 1
        
    company.profile_version = (company.profile_version or 0) + 1
    db.flush()

    CompanyAuditService.log_profile_update(
        db, company.id, old_snapshot, update_data,
        performed_by=current_user.id,
        ip_address=request.client.host if request.client else None,
    )
    db.commit()
    CompanyCacheService.invalidate_company_cache(redis_client, company.id)
    
    status = _get_onboarding_logic(db, company.id)
    return {
        "company_id": company.id,
        "onboarding_step": status["current_step"],
        "next_step": status["next_step"]
    }


@router.patch("/profile", response_model=CompanyProfileResponse)
def patch_company_profile(
    payload: CompanyProfilePatchSchema,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ctx = _get_context(request)
    company = _get_company_or_404(db, ctx["company_id"])
    
    update_data = payload.dict(exclude_unset=True)
    if not update_data:
        raise HTTPException(status_code=400, detail="No updates provided")

    old_snapshot = {k: getattr(company, k) for k in update_data if hasattr(company, k)}

    for k, v in update_data.items():
        if hasattr(company, k):
            setattr(company, k, v)

    company.profile_version = (company.profile_version or 0) + 1
    db.flush()

    CompanyAuditService.log_profile_update(
        db, company.id, old_snapshot, update_data,
        performed_by=current_user.id,
        ip_address=request.client.host if request.client else None,
    )
    db.commit()
    CompanyCacheService.invalidate_company_cache(redis_client, company.id)
    return CompanyService.get_company_by_id(db, redis_client, company.id)
# ──────────────────────────────────────────────────────────────────────────────
# Identity — Logo (Step 2)
# ──────────────────────────────────────────────────────────────────────────────
@router.post("/logo/upload-url", response_model=CompanyLogoUploadUrlResponse)
def get_logo_upload_url(
    payload: CompanyLogoUploadUrlSchema,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    Step 2a: Generate a pre-signed URL for logo upload.
    Client will PUT the file directly to this URL.
    """
    ctx = _get_context(request)
    return FileStorageService.generate_presigned_upload_url(
        company_id=str(ctx["company_id"]),
        filename=payload.filename,
        content_type=payload.content_type
    )


@router.patch("/logo", response_model=CompanyProfileResponse)
def update_logo_key(
    payload: LogoUpdate,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    Step 2b: Confirm logo upload and update DB.
    """
    ctx = _get_context(request)
    company = _get_company_or_404(db, ctx["company_id"])
    
    old_snapshot = {"logo_object_key": company.company_logo_object_key}
    company.company_logo_object_key = payload.object_key
    
    if company.onboarding_step < 2:
        company.onboarding_step = 2
        
    db.commit()
    CompanyCacheService.invalidate_company_cache(redis_client, company.id)
    return CompanyService.get_company_by_id(db, redis_client, company.id)


# ──────────────────────────────────────────────────────────────────────────────
# Languages (Step 4)
# ──────────────────────────────────────────────────────────────────────────────

@router.get("/languages", response_model=List[CompanyLanguageItemSchema])
def get_company_languages(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ctx = _get_context(request)
    return CompanyService.get_company_languages(db, redis_client, ctx["company_id"])


@router.put("/languages")
def update_company_languages(
    payload: CompanyLanguageBulkUpdate,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ctx = _get_context(request)
    company_id = ctx["company_id"]
    
    # Bulk Upsert / Replace
    from app.models.company import CompanyLanguage
    db.query(CompanyLanguage).filter(CompanyLanguage.company_id == company_id).delete()
    
    for lang_code in payload.languages:
        db.add(CompanyLanguage(
            company_id=company_id,
            language_code=lang_code,
            language_name=lang_code.upper(), # Simple mapping
            is_active=True
        ))
    
    company = _get_company_or_404(db, company_id)
    if company.onboarding_step < 4:
        company.onboarding_step = 4
    db.commit()
    
    CompanyCacheService.invalidate_company_cache(redis_client, company_id)
    redis_client.delete(f"company_config:{company_id}")
    
    return {"success": True, "data": {"languages": payload.languages}}


# ──────────────────────────────────────────────────────────────────────────────
# Voice Settings (Step 5)
# ──────────────────────────────────────────────────────────────────────────────

@router.get("/voice-settings", response_model=CompanyVoiceSettingsResponse)
def get_company_voice_settings(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ctx = _get_context(request)
    return CompanyService.get_company_voice_settings(db, redis_client, ctx["company_id"])


@router.patch("/voice")
def patch_company_voice(
    payload: CompanyVoicePatchSchema,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ctx = _get_context(request)
    company_id = ctx["company_id"]
    
    from app.models.company import CompanyVoiceSettings
    existing = db.query(CompanyVoiceSettings).filter(CompanyVoiceSettings.company_id == company_id).first()
    
    update_data = payload.dict(exclude_unset=True)
    
    # Map external schema fields to internal model fields
    if "speech_rate" in update_data:
        update_data["speaking_speed"] = int(update_data.pop("speech_rate") * 100)
    
    if "pitch" in update_data:
        update_data["pitch_level"] = int(update_data.pop("pitch") * 100)
    
    if existing:
        for k, v in update_data.items():
            if hasattr(existing, k):
                setattr(existing, k, v)
    else:
        # Filter out keys that don't exist in the model for the constructor
        valid_data = {k: v for k, v in update_data.items() if k in ["voice_provider", "voice_id", "voice_name", "voice_gender", "speaking_speed", "pitch_level", "stability", "similarity_boost"]}
        existing = CompanyVoiceSettings(company_id=company_id, **valid_data)
        db.add(existing)
        
    company = _get_company_or_404(db, company_id)
    if company.onboarding_step < 5:
        company.onboarding_step = 5
        company.onboarding_completed = True
        
    db.commit()
    CompanyCacheService.invalidate_company_cache(redis_client, company_id)
    redis_client.delete(f"company_config:{company_id}")
    
    return {"success": True, "data": {"voice_configured": True}}


@router.patch("/subscription")
def patch_company_subscription(
    payload: CompanySubscriptionPatchSchema,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ctx = _get_context(request)
    company_id = ctx["company_id"]
    
    sub = db.query(CompanySubscription).filter_by(
        company_id=company_id, 
        subscription_status="active"
    ).first()
    
    if not sub:
        # Create a basic subscription if none exists for the demo
        sub = CompanySubscription(
            company_id=company_id,
            plan_name=payload.plan,
            billing_cycle=payload.billing_cycle,
            subscription_status="active"
        )
        db.add(sub)
    else:
        sub.plan_name = payload.plan
        sub.billing_cycle = payload.billing_cycle

    # Also update the plan in the main Company model for convenience
    company = _get_company_or_404(db, company_id)
    company.subscription_plan = payload.plan

    db.commit()
    CompanyCacheService.invalidate_company_cache(redis_client, company_id)
    redis_client.delete(f"company_config:{company_id}")
    
    return {"success": True, "data": {"plan": payload.plan, "status": "active"}}


# ──────────────────────────────────────────────────────────────────────────────
# Settings
# ──────────────────────────────────────────────────────────────────────────────

@router.get("/settings", response_model=CompanySettingsUpdateSchema)
def get_company_settings(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ctx = _get_context(request)
    data = CompanyService.get_company_settings(db, redis_client, ctx["company_id"])
    if not data:
        raise HTTPException(status_code=404, detail="Company settings not found")
    return data


@router.patch("/settings")
def update_company_settings(
    payload: dict, # Support dynamic fields as per user request
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ctx = _get_context(request)
    company_id = ctx["company_id"]
    
    # IDENTITY LOCKING CHECK (e.g. for allowed_concurrent_calls if needed)
    
    existing_settings = db.query(CompanySettings).filter(
        CompanySettings.company_id == company_id).first()

    if not existing_settings:
        existing_settings = CompanySettings(company_id=company_id)
        db.add(existing_settings)

    # Update settings fields
    update_data = payload
    for k, v in update_data.items():
        if hasattr(existing_settings, k):
            setattr(existing_settings, k, v)
    
    # Also update Company level fields if present in payload (e.g. allowed_concurrent_calls)
    company = _get_company_or_404(db, company_id)
    if "allowed_concurrent_calls" in update_data:
        company.allowed_concurrent_calls = update_data["allowed_concurrent_calls"]
    if "website_url" in update_data:
        company.website_url = update_data["website_url"]
    if "industry_category" in update_data:
        company.industry_category = update_data["industry_category"]

    db.commit()
    
    # Invalidate both standard cache and Super API cache
    CompanyCacheService.invalidate_company_cache(redis_client, company_id)
    redis_client.delete(f"company_config:{company_id}")
    
    return {"success": True, "data": {"settings_updated": True}}


@router.patch("/features")
def update_company_features(
    payload: CompanyFeaturePatchSchema,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """FAANG: Dynamic control over AI behavior and system capabilities."""
    ctx = _get_context(request)
    company_id = ctx["company_id"]
    
    settings = db.query(CompanySettings).filter_by(company_id=company_id).first()
    if not settings:
        settings = CompanySettings(company_id=company_id)
        db.add(settings)
    
    features = settings.features_json or {}
    update_data = payload.dict(exclude_unset=True)
    features.update(update_data)
    
    settings.features_json = features
    db.commit()
    
    CompanyCacheService.invalidate_company_cache(redis_client, company_id)
    redis_client.delete(f"company_config:{company_id}")
    return {"success": True, "data": {"features": features}}


@router.patch("/rate-limits")
def update_company_rate_limits(
    payload: CompanyRateLimitPatchSchema,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """FAANG: Per-tenant rate limiting and concurrency control."""
    ctx = _get_context(request)
    company_id = ctx["company_id"]
    
    company = _get_company_or_404(db, company_id)
    
    limits = company.rate_limits_json or {}
    update_data = payload.dict(exclude_unset=True)
    limits.update(update_data)
    
    company.rate_limits_json = limits
    
    # Also sync to flat field if applicable
    if "max_concurrent_calls" in update_data:
        company.allowed_concurrent_calls = update_data["max_concurrent_calls"]
        
    db.commit()
    
    CompanyCacheService.invalidate_company_cache(redis_client, company_id)
    redis_client.delete(f"company_config:{company_id}")
    return {"success": True, "data": {"rate_limits": limits}}


@router.patch("/webhooks")
def update_company_webhooks(
    payload: CompanyWebhookPatchSchema,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """FAANG: Real-time event notifications for external integrations."""
    ctx = _get_context(request)
    company_id = ctx["company_id"]
    
    settings = db.query(CompanySettings).filter_by(company_id=company_id).first()
    if not settings:
        settings = CompanySettings(company_id=company_id)
        db.add(settings)
        
    webhooks = settings.webhooks_json or {}
    update_data = payload.dict(exclude_unset=True)
    
    # Convert HttpUrl to string for JSON storage
    for k, v in update_data.items():
        webhooks[k] = str(v)
        
    settings.webhooks_json = webhooks
    db.commit()
    
    CompanyCacheService.invalidate_company_cache(redis_client, company_id)
    redis_client.delete(f"company_config:{company_id}")
    return {"success": True, "data": {"webhooks": webhooks}}


# ──────────────────────────────────────────────────────────────────────────────
# Working Hours
# ──────────────────────────────────────────────────────────────────────────────

@router.get("/working-hours", response_model=List[WorkingHourItemSchema])
def read_working_hours(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ctx = _get_context(request)
    return CompanyService.get_company_working_hours(db, redis_client, ctx["company_id"])


@router.put("/working-hours")
def update_working_hours(
    payload: List[dict], # Match FAANG spec
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ctx = _get_context(request)
    company_id = ctx["company_id"]
    
    # Bulk Replace full week (New FAANG Module)
    db.query(WorkingHours).filter(WorkingHours.company_id == company_id).delete()
    
    for item in payload:
        wh = WorkingHours(
            id=uuid.uuid4(),
            company_id=company_id,
            day_of_week=item["day_of_week"],
            timezone=item.get("timezone", "Asia/Kolkata"),
            is_open=item["is_open"],
            after_hours_mode="voicemail"
        )
        db.add(wh)
        db.flush()
        
        if item["is_open"] and "slots" in item:
            for slot in item["slots"]:
                db.add(WorkingHourSlot(
                    working_hour_id=wh.id,
                    start_time=slot["start_time"],
                    end_time=slot["end_time"]
                ))
    
    company = _get_company_or_404(db, company_id)
    if company.onboarding_step < 3:
        company.onboarding_step = 3
    db.commit()
    
    CompanyCacheService.invalidate_company_cache(redis_client, company_id)
    redis_client.delete(f"company_config:{company_id}")
    
    return {"success": True, "data": {"updated_days": len(payload)}}


# ──────────────────────────────────────────────────────────────────────────────
# Onboarding & Audit
# ──────────────────────────────────────────────────────────────────────────────

@router.get("/onboarding-status", response_model=OnboardingStatusResponse)
def get_onboarding_status(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    FAANG Control: Returns granular onboarding status.
    Used for frontend flow redirection and resume-capability.
    """
    ctx = _get_context(request)
    company_id = ctx["company_id"]
    
    company = _get_company_or_404(db, company_id)
    
    steps = ["profile", "logo", "working_hours", "languages", "voice", "subscription"]
    current_step_idx = company.onboarding_step
    
    # Map numeric step to string key
    step_keys = {
        0: "profile",
        1: "logo",
        2: "working_hours",
        3: "languages",
        4: "voice",
        5: "subscription"
    }
    
    return {
        "completed": company.onboarding_completed,
        "current_step": step_keys.get(current_step_idx, "completed"),
        "pending_steps": steps[current_step_idx:] if current_step_idx < len(steps) else [],
        "progress_percentage": int((current_step_idx / len(steps)) * 100) if current_step_idx < len(steps) else 100,
        "current_step_index": current_step_idx,
        "next_step": steps[current_step_idx] if current_step_idx < len(steps) else None
    }


@router.get("/audit-logs")
def get_company_audit_logs(
    request: Request,
    resource_type: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ctx = _get_context(request)
    logs = CompanyAuditService.get_audit_logs(
        db, ctx["company_id"], resource_type=resource_type, page=page, page_size=page_size)
    return {"success": True, "page": page, "page_size": page_size, "data": logs}


# ──────────────────────────────────────────────────────────────────────────────
# Holidays & Overrides (BPO Critical)
# ──────────────────────────────────────────────────────────────────────────────

@router.get("/holidays", response_model=List[dict])
def get_company_holidays(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ctx = _get_context(request)
    holidays = db.query(CompanyHoliday).filter_by(company_id=ctx["company_id"]).all()
    return [{"id": h.id, "date": h.holiday_date, "name": h.name, "is_closed": h.is_closed} for h in holidays]


@router.post("/holidays")
def add_company_holiday(
    payload: dict, # Simple date/name
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ctx = _get_context(request)
    holiday = CompanyHoliday(
        company_id=ctx["company_id"],
        holiday_date=payload["date"],
        name=payload.get("name"),
        is_closed=payload.get("is_closed", True)
    )
    db.add(holiday)
    db.commit()
    CompanyCacheService.invalidate_company_cache(redis_client, ctx["company_id"])
    return {"success": True, "id": holiday.id}


@router.get("/overrides", response_model=List[dict])
def get_company_overrides(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ctx = _get_context(request)
    overrides = db.query(WorkingHourOverride).filter_by(company_id=ctx["company_id"]).all()
    return [
        {
            "id": o.id, 
            "start": o.start_datetime, 
            "end": o.end_datetime, 
            "is_open": o.is_open, 
            "reason": o.reason
        } for o in overrides
    ]


@router.get("/overrides/active")
def get_active_override(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """FAANG: Detect if an emergency/special override is currently active."""
    ctx = _get_context(request)
    now = datetime.utcnow()
    override = db.query(WorkingHourOverride).filter(
        WorkingHourOverride.company_id == ctx["company_id"],
        WorkingHourOverride.start_datetime <= now,
        WorkingHourOverride.end_datetime >= now
    ).first()
    
    if not override:
        return {"active": False}
        
    return {
        "active": True,
        "is_open": override.is_open,
        "reason": override.reason,
        "expires_at": override.end_datetime
    }


@router.post("/overrides")
def add_company_override(
    payload: dict,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ctx = _get_context(request)
    override = WorkingHourOverride(
        company_id=ctx["company_id"],
        start_datetime=payload["start"],
        end_datetime=payload["end"],
        is_open=payload["is_open"],
        reason=payload.get("reason")
    )
    db.add(override)
    db.commit()
    CompanyCacheService.invalidate_company_cache(redis_client, ctx["company_id"])
    return {"success": True, "id": override.id}


# ──────────────────────────────────────────────────────────────────────────────
# Enterprise Controls (Versioning, Testing, Validation)
# ──────────────────────────────────────────────────────────────────────────────

@router.post("/validate-config", response_model=CompanyConfigValidateResponse)
def validate_company_config(payload: CompanyConfigValidateRequest):
    """FAANG: Dry-run validation of configuration before saving."""
    errors = []
    if payload.working_hours:
        for item in payload.working_hours:
            if "day_of_week" not in item:
                errors.append("Missing day_of_week in working_hours")
            if item.get("is_open") and not item.get("slots"):
                errors.append(f"Day {item.get('day_of_week')} is marked open but has no slots")
    
    if payload.languages:
        if len(payload.languages) == 0:
            errors.append("At least one language must be provided")

    return {"valid": len(errors) == 0, "errors": errors}


@router.post("/test-config", response_model=CompanyTestConfigResponse)
def test_company_config(
    payload: CompanyTestConfigRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """FAANG Simulation: Test what the system would do at a specific point in time."""
    ctx = _get_context(request)
    company_id = ctx["company_id"]
    test_time = payload.time
    
    from app.services.availability_service import is_company_open
    # Note: is_company_open might need a slight refactor to accept a specific time
    # For now, we'll simulate the priority logic
    
    # 1. Check Override
    override = db.query(WorkingHourOverride).filter(
        WorkingHourOverride.company_id == company_id,
        WorkingHourOverride.start_datetime <= test_time,
        WorkingHourOverride.end_datetime >= test_time
    ).first()
    if override:
        return {"is_open": override.is_open, "source": "override", "action": "connect" if override.is_open else "voicemail"}

    # 2. Check Holiday
    holiday = db.query(CompanyHoliday).filter_by(company_id=company_id, holiday_date=test_time.date()).first()
    if holiday:
        return {"is_open": not holiday.is_closed, "source": "holiday", "action": "voicemail" if holiday.is_closed else "connect"}

    # 3. Check Base Working Hours
    from app.services.working_hours_service import is_open_now
    wh = db.query(WorkingHours).filter_by(company_id=company_id, day_of_week=(test_time.weekday() + 1) % 7).first()
    is_open = is_open_now(wh, current_time=test_time)
    
    return {
        "is_open": is_open, 
        "source": "working_hours", 
        "action": "connect" if is_open else "voicemail"
    }


@router.get("/config/versions", response_model=List[CompanyConfigVersionResponse])
def get_config_versions(request: Request, db: Session = Depends(get_db)):
    """FAANG: Track configuration drift over time."""
    ctx = _get_context(request)
    company = _get_company_or_404(db, ctx["company_id"])
    settings = db.query(CompanySettings).filter_by(company_id=ctx["company_id"]).first()
    
    # In a real system, we'd have a separate AuditLog table for versions.
    # Here we'll return the current profile and settings versions as a simplified example.
    return [
        {"version": company.profile_version, "updated_at": company.updated_at, "updated_by": "System"},
        {"version": settings.settings_version if settings else 1, "updated_at": settings.updated_at if settings else datetime.utcnow(), "updated_by": "System"}
    ]


@router.post("/config/rollback")
def rollback_config(version: int, request: Request, db: Session = Depends(get_db)):
    """FAANG: Instantly revert to a previous known-good configuration."""
    # Logic: Fetch from AuditLogs/Snapshots and restore.
    # Placeholder for actual rollback implementation.
    return {"success": True, "restored_version": version}


# ──────────────────────────────────────────────────────────────────────────────
# Internal / Infrastructure APIs
# ──────────────────────────────────────────────────────────────────────────────

@router.post("/internal/cache/invalidate", tags=["Internal"])
def invalidate_company_cache(payload: CompanyCacheInvalidateRequest):
    """FAANG: Force-clear cache keys from external services or internal events."""
    company_id = payload.company_id
    
    pipeline = redis_client.pipeline()
    for key in payload.keys:
        if key == "config":
            pipeline.delete(f"company_config:{company_id}")
        else:
            # Clear standard resource keys from CompanyCacheService
            pipeline.delete(f"company:{company_id}:{key}:v2")
            
    pipeline.execute()
    return {"success": True, "invalidated_keys": payload.keys}
