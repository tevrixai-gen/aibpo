from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import select, update, delete
from uuid import UUID
import logging

from app.models.domain import Domain, CompanyDomain
from app.models.company_domain_override import CompanyDomainOverride
from app.models.domain_templates import (
    PromptTemplate, FAQTemplate, RuleTemplate, ProductTemplate, EscalationTemplate
)

logger = logging.getLogger(__name__)

class DomainService:
    @staticmethod
    def create_domain(db: Session, payload: Any) -> Domain:
        existing = db.query(Domain).filter(Domain.domain_name == payload.domain_name).first()
        if existing:
            raise Exception("Domain already exists")
        
        domain = Domain(
            domain_name=payload.domain_name,
            display_name=payload.display_name,
            description=payload.description
        )
        db.add(domain)
        db.commit()
        db.refresh(domain)
        return domain

    @staticmethod
    def assign_to_company(db: Session, company_id: UUID, payload: Any) -> CompanyDomain:
        # Check if already assigned
        existing = db.query(CompanyDomain).filter(
            CompanyDomain.company_id == company_id,
            CompanyDomain.domain_id == payload.domain_id
        ).first()
        
        if existing:
            return existing

        assignment = CompanyDomain(
            company_id=company_id,
            domain_id=payload.domain_id,
            is_primary=payload.is_primary
        )
        db.add(assignment)
        db.commit()
        db.refresh(assignment)
        return assignment

    @staticmethod
    def update_override(db: Session, company_id: UUID, domain_id: UUID, payload: Any) -> CompanyDomainOverride:
        override = db.query(CompanyDomainOverride).filter(
            CompanyDomainOverride.company_id == company_id,
            CompanyDomainOverride.domain_id == domain_id
        ).first()

        if not override:
            override = CompanyDomainOverride(
                company_id=company_id,
                domain_id=domain_id
            )
            db.add(override)
        
        # Update fields
        update_data = payload.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(override, key, value)
        
        db.commit()
        db.refresh(override)
        return override

    @staticmethod
    def add_prompt_template(db: Session, domain_id: UUID, payload: Any) -> PromptTemplate:
        template = PromptTemplate(
            domain_id=domain_id,
            template_name=payload.template_name,
            prompt_text=payload.prompt_text,
            language_code=payload.language_code,
            version=payload.version
        )
        db.add(template)
        db.commit()
        db.refresh(template)
        return template

    @staticmethod
    def add_faq_template(db: Session, domain_id: UUID, payload: Any) -> FAQTemplate:
        template = FAQTemplate(
            domain_id=domain_id,
            question=payload.question,
            answer=payload.answer,
            language_code=payload.language_code
        )
        db.add(template)
        db.commit()
        db.refresh(template)
        return template

    @staticmethod
    def add_rule_template(db: Session, domain_id: UUID, payload: Any) -> RuleTemplate:
        template = RuleTemplate(
            domain_id=domain_id,
            rule_name=payload.rule_name,
            rule_value=payload.rule_value
        )
        db.add(template)
        db.commit()
        db.refresh(template)
        return template

    @staticmethod
    def add_product_template(db: Session, domain_id: UUID, payload: Any) -> ProductTemplate:
        template = ProductTemplate(
            domain_id=domain_id,
            product_name=payload.product_name,
            description=payload.description
        )
        db.add(template)
        db.commit()
        db.refresh(template)
        return template

    @staticmethod
    def add_escalation_template(db: Session, domain_id: UUID, payload: Any) -> EscalationTemplate:
        template = EscalationTemplate(
            domain_id=domain_id,
            escalation_type=payload.escalation_type,
            target_queue=payload.target_queue
        )
        db.add(template)
        db.commit()
        db.refresh(template)
        return template