import json
from app.repositories.ai_agent_repository import AIAgentRepository
from app.core.redis import redis_client


class AIAgentService:

    @staticmethod
    async def create_agent(db, company_id, payload):
        payload["company_id"] = company_id
        payload["agent_code"] = payload["agent_name"].lower().replace(" ", "_")

        agent = await AIAgentRepository.create_agent(db, payload)
        
        # Warm Cache
        await redis_client.set(f"agent:{agent.id}", json.dumps(payload))
        
        return agent

    @staticmethod
    async def get_cached_agent(agent_id: str):
        data = await redis_client.get(f"agent:{agent_id}")
        if data:
            return json.loads(data)
        return None

    @staticmethod
    async def add_prompt(db, agent_id, payload):
        payload["ai_agent_id"] = agent_id
        return await AIAgentRepository.create_prompt(db, payload)

    @staticmethod
    async def add_language(db, agent_id, payload):
        payload["ai_agent_id"] = agent_id
        return await AIAgentRepository.create_language(db, payload)

    @staticmethod
    async def attach_products(db, agent_id, product_ids):
        for product_id in product_ids:
            await AIAgentRepository.create_agent_product(
                db,
                {
                    "ai_agent_id": agent_id,
                    "company_product_id": product_id
                }
            )

    @staticmethod
    async def attach_escalations(db, agent_id, escalation_rule_ids):
        for escalation_rule_id in escalation_rule_ids:
            await AIAgentRepository.create_agent_escalation(
                db,
                {
                    "ai_agent_id": agent_id,
                    "escalation_rule_id": escalation_rule_id
                }
            )