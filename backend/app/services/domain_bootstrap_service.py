# services/domain_bootstrap_service.py

import uuid
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, select
from typing import Dict, Any, Optional

from app.models.domain import Domain, DomainAgent, CompanyDomain
from app.models.ai_agent import AiAgent

logger = logging.getLogger(__name__)

class DomainBootstrapService:
    """
    FAANG-Level Domain Bootstrap Service.
    Responsible for initializing a company's AI environment based on a master domain.
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def bootstrap(self, company_id: str, domain_id: str) -> Dict[str, Any]:
        """
        Main entry point for domain bootstrapping.
        Idempotent: Can be called multiple times safely.
        """
        logger.info(f"Bootstrapping domain '{domain_id}' for company '{company_id}'")

        # 1. Get Domain and its Master Agent
        domain = await self._get_domain(domain_id)
        if not domain:
            raise Exception(f"Domain '{domain_id}' not found")

        master_agent = await self._get_master_agent(domain_id)
        if not master_agent:
            raise Exception(f"No active master agent found for domain '{domain_id}'")

        # 2. Check for existing bootstrap (Idempotency)
        existing_agent = await self._get_company_agent(company_id, domain_id)
        if existing_agent:
            logger.info(f"Company '{company_id}' already has an agent for domain '{domain_id}'")
            return {
                "status": "already_initialized",
                "agent_id": str(existing_agent.id),
                "domain": domain_id
            }

        # 3. Create Company-Specific AI Agent (Cloned from Master)
        agent_id = uuid.uuid4()
        version_id = uuid.uuid4()
        
        await self._create_company_agent(
            agent_id=agent_id,
            company_id=company_id,
            domain_id=domain_id,
            master_agent=master_agent,
            active_version_id=version_id
        )

        # 4. Create Initial Version
        await self._create_agent_version(
            version_id=version_id,
            agent_id=agent_id,
            master_agent=master_agent
        )

        # 5. Create Company-Domain Mapping
        await self._create_company_domain_mapping(
            company_id=company_id,
            domain_id=domain_id,
            agent_id=agent_id
        )

        await self.db.commit()

        logger.info(f"Successfully bootstrapped domain '{domain_id}' for company '{company_id}'")

        return {
            "status": "success",
            "agent_id": str(agent_id),
            "domain": domain_id,
            "message": f"AI Agent for {domain_id} initialized successfully."
        }

    async def _get_domain(self, domain_id: str):
        result = await self.db.execute(
            text("SELECT id, name FROM domains WHERE id = :id AND is_active = true"),
            {"id": domain_id}
        )
        return result.fetchone()

    async def _get_master_agent(self, domain_id: str):
        result = await self.db.execute(
            text("""
                SELECT id, name, base_prompt, default_tone, rules, compliance, products
                FROM domain_agents 
                WHERE domain_id = :domain_id AND is_active = true
                ORDER BY created_at DESC LIMIT 1
            """),
            {"domain_id": domain_id}
        )
        row = result.fetchone()
        if row:
            return dict(row._mapping)
        return None

    async def _get_company_agent(self, company_id: str, domain_id: str):
        result = await self.db.execute(
            text("SELECT id FROM ai_agents WHERE company_id = :c AND domain_id = :d LIMIT 1"),
            {"c": company_id, "d": domain_id}
        )
        return result.fetchone()

    async def _create_company_agent(self, agent_id: uuid.UUID, company_id: str, domain_id: str, master_agent: Dict[str, Any], active_version_id: uuid.UUID):
        await self.db.execute(
            text("""
                INSERT INTO ai_agents (
                    id, company_id, domain_id, name, goal, system_prompt, tone, rules, active_version_id, is_active, created_at, updated_at
                )
                VALUES (
                    :id, :company_id, :domain_id, :name, :goal, :prompt, :tone, :rules, :active_version_id, true, now(), now()
                )
            """),
            {
                "id": agent_id,
                "company_id": company_id,
                "domain_id": domain_id,
                "name": f"{master_agent['name']} (Company Instance)",
                "goal": f"Execute {domain_id} workflows with high precision.",
                "prompt": master_agent['base_prompt'],
                "tone": master_agent['default_tone'] or "professional",
                "rules": master_agent['rules'],
                "active_version_id": active_version_id
            }
        )

    async def _create_agent_version(self, version_id: uuid.UUID, agent_id: uuid.UUID, master_agent: Dict[str, Any]):
        await self.db.execute(
            text("""
                INSERT INTO ai_agent_versions (
                    id, agent_id, version_name, system_prompt, model, temperature, max_tokens, status, created_at, updated_at
                )
                VALUES (
                    :id, :agent_id, 'v1', :prompt, 'gpt-4o-mini', 0.7, 1000, 'published', now(), now()
                )
            """),
            {
                "id": version_id,
                "agent_id": agent_id,
                "prompt": master_agent['base_prompt']
            }
        )

    async def _create_company_domain_mapping(self, company_id: str, domain_id: str, agent_id: uuid.UUID):
        await self.db.execute(
            text("""
                INSERT INTO company_domains (id, company_id, domain_id, agent_id, is_active, created_at)
                VALUES (:id, :company_id, :domain_id, :agent_id, true, now())
                ON CONFLICT (company_id, domain_id) DO UPDATE SET agent_id = :agent_id
            """),
            {
                "id": uuid.uuid4(),
                "company_id": company_id,
                "domain_id": domain_id,
                "agent_id": agent_id
            }
        )
