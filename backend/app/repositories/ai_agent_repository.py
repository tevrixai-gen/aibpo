from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai_agent import AIAgent
from app.models.ai_agent_prompt import AIAgentPrompt
from app.models.agent_language import AgentLanguage
from app.models.agent_allowed_product import AgentAllowedProduct
from app.models.agent_escalation import AgentEscalation


class AIAgentRepository:

    @staticmethod
    async def create_agent(db: AsyncSession, payload: dict):
        agent = AIAgent(**payload)
        db.add(agent)
        await db.flush()
        await db.refresh(agent)
        return agent

    @staticmethod
    async def get_agent_by_id(db: AsyncSession, agent_id):
        query = select(AIAgent).where(AIAgent.id == agent_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def create_prompt(db: AsyncSession, payload: dict):
        prompt = AIAgentPrompt(**payload)
        db.add(prompt)
        await db.flush()
        return prompt

    @staticmethod
    async def create_language(db: AsyncSession, payload: dict):
        language = AgentLanguage(**payload)
        db.add(language)
        await db.flush()
        return language

    @staticmethod
    async def create_agent_product(db: AsyncSession, payload: dict):
        agent_product = AgentAllowedProduct(**payload)
        db.add(agent_product)
        await db.flush()
        return agent_product

    @staticmethod
    async def create_agent_escalation(db: AsyncSession, payload: dict):
        agent_escalation = AgentEscalation(**payload)
        db.add(agent_escalation)
        await db.flush()
        return agent_escalation

