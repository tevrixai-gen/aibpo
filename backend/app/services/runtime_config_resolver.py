# services/runtime_config_resolver.py

import json
import logging
from typing import Dict, Any, Optional
from cachetools import TTLCache
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from redis.asyncio import Redis

logger = logging.getLogger(__name__)

# L1 Cache: High-speed in-memory cache for local instances
# Max 10k configs, 60s TTL for safety with invalidation
L1_CACHE = TTLCache(maxsize=10000, ttl=60)

class RuntimeConfigResolver:
    """
    FAANG-Grade Runtime Config Resolver.
    Layered caching (L1 In-Memory, L2 Redis, L3 DB) with deterministic merging.
    """

    def __init__(self, db: AsyncSession, redis: Redis):
        self.db = db
        self.redis = redis

    def _get_cache_key(self, company_id: str, agent_id: str, version_id: str) -> str:
        return f"runtime:{company_id}:{agent_id}:{version_id}"

    async def get_config(self, company_id: str, agent_id: str) -> Dict[str, Any]:
        """
        Retrieves the merged runtime configuration for an agent.
        Target Latency: <5ms (L1), <15ms (L2).
        """
        # 1. Resolve active version ID
        version_id = await self._get_active_version(company_id, agent_id)
        if not version_id:
            raise Exception(f"No active version found for agent {agent_id}")

        cache_key = self._get_cache_key(company_id, agent_id, version_id)

        # ⚡ L1 CACHE HIT
        if cache_key in L1_CACHE:
            return L1_CACHE[cache_key]

        # ⚡ L2 CACHE HIT (REDIS)
        cached = await self.redis.get(cache_key)
        if cached:
            config = json.loads(cached)
            L1_CACHE[cache_key] = config
            return config

        # 🐢 DB FALLBACK (MISS)
        config = await self._build_config(company_id, agent_id, version_id)

        # 🚀 POPULATE CACHE
        await self.redis.set(cache_key, json.dumps(config), ex=300) # 5 min TTL
        L1_CACHE[cache_key] = config

        return config

    async def _get_active_version(self, company_id: str, agent_id: str) -> Optional[str]:
        """Resolves the currently active version for the given agent."""
        # Check L1/L2 for active version mapping too? For now, DB is okay as it's often cached by SA.
        result = await self.db.execute(
            text("SELECT active_version_id FROM ai_agents WHERE id = :agent_id AND company_id = :company_id"),
            {"agent_id": agent_id, "company_id": company_id}
        )
        row = result.fetchone()
        return str(row[0]) if row and row[0] else None

    async def _build_config(self, company_id: str, agent_id: str, version_id: str) -> Dict[str, Any]:
        """
        Performs the deterministic merge of Domain + Agent + Version + Overrides.
        """
        # Note: mapping ai_agents as 'a', ai_agent_versions as 'v', company_domain_configs as 'o'
        result = await self.db.execute(
            text("""
                SELECT 
                    a.domain_id,
                    v.system_prompt,
                    v.model,
                    v.temperature,
                    v.max_tokens,
                    o.tone as override_tone,
                    o.language as override_lang,
                    o.custom_prompt as override_prompt,
                    o.extra_rules as override_rules
                FROM ai_agents a
                JOIN ai_agent_versions v ON v.agent_id = a.id
                LEFT JOIN company_domain_configs o 
                    ON o.company_id = a.company_id AND o.domain_id = a.domain_id
                WHERE a.id = :agent AND a.company_id = :company AND v.id = :version
            """),
            {
                "company": company_id,
                "agent": agent_id,
                "version": version_id
            }
        )

        row = result.fetchone()
        if not row:
            raise Exception("Agent configuration not found in database")
        
        data = row._mapping

        # 🔥 DETERMINISTIC MERGE LOGIC
        final_prompt = self._merge_prompt(
            version_prompt=data["system_prompt"],
            override_prompt=data["override_prompt"]
        )

        return {
            "domain": data["domain_id"],
            "prompt": final_prompt,
            "model": data["model"],
            "settings": {
                "temperature": data["temperature"],
                "max_tokens": data["max_tokens"]
            },
            "tone": data["override_tone"] or "professional",
            "language": data["override_lang"] or "en",
            "rules": data["override_rules"] or [],
            "version_id": version_id
        }

    def _merge_prompt(self, version_prompt: str, override_prompt: Optional[str]) -> str:
        """
        Fuses the base version prompt with company-specific overrides.
        """
        if not override_prompt:
            return version_prompt
            
        return f"""
{version_prompt}

### COMPANY SPECIFIC INSTRUCTIONS ###
{override_prompt}
"""

    async def invalidate(self, company_id: str, agent_id: str, version_id: str):
        """Invalidates cache layers for a specific config."""
        cache_key = self._get_cache_key(company_id, agent_id, version_id)
        await self.redis.delete(cache_key)
        if cache_key in L1_CACHE:
            del L1_CACHE[cache_key]
        logger.info(f"Invalidated runtime cache for {cache_key}")
