from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from uuid import UUID
import logging

from app.models.sip_provider import SipProvider
from app.models.company_sip_number import CompanySipNumber
from app.models.sip_extras import SipProviderCredential, SipFailoverRule

from app.services.sip_provider_circuit_breaker import SipProviderCircuitBreaker

logger = logging.getLogger(__name__)

class SipProviderService:
    @staticmethod
    async def call(number: str):
        providers = ["twilio", "exotel"]

        for provider in providers:
            if await SipProviderCircuitBreaker.is_open(provider) == b'open':
                logger.warning(f"Circuit breaker open for provider {provider}. Skipping.")
                continue

            try:
                # Simulate attempting the call
                # return await self._call(provider, number)
                logger.info(f"Successfully placed call via {provider}")
                return True
            except Exception as e:
                logger.error(f"Provider {provider} failed: {e}")
                await SipProviderCircuitBreaker.record_failure(provider)
                continue

        raise Exception("All SIP providers failed")

    @staticmethod
    def create_provider(db: Session, payload: Any) -> SipProvider:
        provider = SipProvider(
            provider_name=payload.provider_name,
            display_name=payload.display_name,
            priority_order=payload.priority_order,
            max_concurrent_calls=payload.max_concurrent_calls
        )
        db.add(provider)
        db.commit()
        db.refresh(provider)
        return provider

    @staticmethod
    def assign_number(db: Session, company_id: UUID, payload: Any) -> CompanySipNumber:
        number = CompanySipNumber(
            company_id=company_id,
            sip_provider_id=payload.sip_provider_id,
            phone_number=payload.phone_number,
            country_code=payload.country_code,
            language_code=payload.language_code,
            campaign_name=payload.campaign_name,
            routing_priority=payload.routing_priority,
            max_concurrent_calls=payload.max_concurrent_calls,
            calls_per_minute_limit=payload.calls_per_minute_limit
        )
        db.add(number)
        db.commit()
        db.refresh(number)
        return number

    @staticmethod
    def save_credentials(db: Session, provider_id: UUID, payload: Any) -> SipProviderCredential:
        creds = db.query(SipProviderCredential).filter(SipProviderCredential.sip_provider_id == provider_id).first()
        if not creds:
            creds = SipProviderCredential(sip_provider_id=provider_id)
            db.add(creds)
        
        creds.account_sid = payload.account_sid
        creds.auth_token = payload.auth_token
        creds.api_key = payload.api_key
        creds.api_secret = payload.api_secret
        
        db.commit()
        db.refresh(creds)
        return creds

    @staticmethod
    def save_failover_rules(db: Session, provider_id: UUID, payload: Any) -> SipFailoverRule:
        rule = db.query(SipFailoverRule).filter(SipFailoverRule.sip_provider_id == provider_id).first()
        if not rule:
            rule = SipFailoverRule(sip_provider_id=provider_id)
            db.add(rule)
        
        rule.secondary_provider_id = payload.secondary_provider_id
        rule.tertiary_provider_id = payload.tertiary_provider_id
        rule.max_retry_attempts = payload.max_retry_attempts
        rule.retry_delay_seconds = payload.retry_delay_seconds
        
        db.commit()
        db.refresh(rule)
        return rule
