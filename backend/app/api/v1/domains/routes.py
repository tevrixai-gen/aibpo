from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List
import json
import logging
from redis import Redis as SyncRedis

logger = logging.getLogger(__name__)

from app.db.session import get_db
from app.core.config import settings
from app.core.security import get_current_active_user
from app.services.domain_service import DomainService
from app.schemas.auth_schema import ResponseBase
from app.models.domain import Domain, DomainAgent, CompanyDomain, CompanyDomainConfig
from app.models.user import User
from app.api.v1.domains.schemas import (
    DomainCreate, DomainResponse, DomainAssignment, DomainOverrideUpdate,
    PromptTemplateCreate, FAQTemplateCreate, RuleTemplateCreate,
    ProductTemplateCreate, EscalationTemplateCreate
)
from app.schemas.domain_schema import (
    CompanyDomainSelect, CompanyDomainConfigUpdate, CompanyDomainRuntimeConfig
)

router = APIRouter(prefix="/domains", tags=["Domains"])

# Shared Redis client
redis_client = SyncRedis(host=settings.REDIS_HOST, port=settings.REDIS_PORT, db=settings.REDIS_DB_CACHE, decode_responses=True)

@router.get("", response_model=dict)
def get_all_domains(db: Session = Depends(get_db)):
    """FAANG: Public cached list of domains."""
    cache_key = "master_domains"
    cached = redis_client.get(cache_key)
    if cached:
        return {"success": True, "data": json.loads(cached)}
        
    domains = db.query(Domain).filter_by(is_active=True).all()
    data = [{"id": str(d.id), "name": d.domain_name, "description": d.description} for d in domains]
    
    redis_client.set(cache_key, json.dumps(data), ex=86400) # 24h cache
    return {"success": True, "data": data}

@router.post("", response_model=ResponseBase)
def create_domain(payload: DomainCreate, db: Session = Depends(get_db)):
    """POST /api/v1/domains"""
    try:
        domain = DomainService.create_domain(db, payload)
        return {
            "success": True, 
            "message": "Domain created successfully",
            "data": {"id": str(domain.id), "domain_name": domain.domain_name}
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

from app.services.domain_bootstrap_service import DomainBootstrapService
from app.core.database import get_async_db
from sqlalchemy.ext.asyncio import AsyncSession

@router.post("/company/select", response_model=dict)
async def select_company_domain(
    payload: CompanyDomainSelect,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    FAANG: Select a master domain for the company and bootstrap the AI environment.
    This clones the domain intelligence into a company-specific agent.
    """
    company_id = str(current_user.company_id)
    
    service = DomainBootstrapService(db)
    try:
        result = await service.bootstrap(
            company_id=company_id,
            domain_id=payload.domain_id
        )
        
        # Invalidate cache
        redis_client.delete(f"company_domain:{company_id}")
        redis_client.delete(f"company_domain_runtime:{company_id}")
        
        return result
    except Exception as e:
        logger.error(f"Bootstrap failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))

from app.services.runtime_config_resolver import RuntimeConfigResolver

@router.get("/company/runtime-config/{agent_id}", response_model=dict)
async def get_runtime_config(
    agent_id: str,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    FAANG: Get the resolved, merged runtime configuration for an agent.
    Optimized with L1/L2 caching.
    """
    company_id = str(current_user.company_id)
    
    # We use the authoritative async redis client from core.redis
    from app.core.redis import redis_client
    
    resolver = RuntimeConfigResolver(db, redis_client)
    try:
        config = await resolver.get_config(
            company_id=company_id,
            agent_id=agent_id
        )
        return config
    except Exception as e:
        logger.error(f"Failed to resolve runtime config: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{id}/prompt-templates", response_model=ResponseBase)
def create_prompt_template(id: UUID, payload: PromptTemplateCreate, db: Session = Depends(get_db)):
    DomainService.add_prompt_template(db, id, payload)
    return {"success": True, "message": "Prompt template created successfully"}

@router.post("/{id}/faq-templates", response_model=ResponseBase)
def create_faq_template(id: UUID, payload: FAQTemplateCreate, db: Session = Depends(get_db)):
    DomainService.add_faq_template(db, id, payload)
    return {"success": True, "message": "FAQ template created successfully"}

@router.post("/{id}/rule-templates", response_model=ResponseBase)
def create_rule_template(id: UUID, payload: RuleTemplateCreate, db: Session = Depends(get_db)):
    DomainService.add_rule_template(db, id, payload)
    return {"success": True, "message": "Rule template created successfully"}

@router.post("/{id}/product-templates", response_model=ResponseBase)
def create_product_template(id: UUID, payload: ProductTemplateCreate, db: Session = Depends(get_db)):
    DomainService.add_product_template(db, id, payload)
    return {"success": True, "message": "Product template created successfully"}

@router.post("/{id}/escalation-templates", response_model=ResponseBase)
def create_escalation_template(id: UUID, payload: EscalationTemplateCreate, db: Session = Depends(get_db)):
    DomainService.add_escalation_template(db, id, payload)
    return {"success": True, "message": "Escalation template created successfully"}

@router.put("/{company_id}/domains/{domain_id}/overrides", response_model=ResponseBase)
def update_domain_overrides(
    company_id: UUID, domain_id: UUID, payload: DomainOverrideUpdate, db: Session = Depends(get_db)
):
    DomainService.update_override(db, company_id, domain_id, payload)
    return {"success": True, "message": "Company domain override updated successfully"}
