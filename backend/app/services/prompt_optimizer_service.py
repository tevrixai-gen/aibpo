import logging
from typing import List
from app.services.llm_client import call_llm
from app.models.ai_optimization import BadCase, AIVersion
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

class PromptOptimizerService:
    """
    FAANG: Self-improving prompt engineering.
    Analyzes failures and updates system prompts automatically.
    """
    
    @staticmethod
    async def optimize_prompt(
        current_prompt: str,
        bad_cases: List[BadCase]
    ) -> str:
        if not bad_cases:
            return current_prompt
            
        failure_examples = "\n\n".join([
            f"USER INPUT: {c.input_text}\nAI FAILED RESPONSE: {c.response_text}\nFAILURE REASON: {c.reason}"
            for c in bad_cases[:10] # Top 10 failures
        ])
        
        meta_prompt = f"""
You are an expert AI Prompt Engineer at a FAANG company.

OBJECTIVE:
Improve the following System Prompt to prevent specific failures observed in production.

CURRENT SYSTEM PROMPT:
{current_prompt}

OBSERVED FAILURES:
{failure_examples}

INSTRUCTIONS:
1. Analyze the root cause of these failures.
2. Update the system prompt with better instructions, constraints, or examples.
3. Keep the prompt concise but effective.
4. Return ONLY the improved system prompt text. Do not include explanations.

IMPROVED SYSTEM PROMPT:
"""
        
        try:
            new_prompt = await call_llm(meta_prompt)
            return new_prompt.strip()
        except Exception as e:
            logger.error(f"Prompt optimization failed: {e}")
            return current_prompt

    @classmethod
    async def run_optimization_cycle(cls, db: Session, tenant_id: str, version_name: str):
        # 1. Get current stable version
        version = db.query(AIVersion).filter(AIVersion.is_stable == True).first()
        if not version:
            logger.warning("No stable version found to optimize.")
            return
            
        # 2. Get recent bad cases
        bad_cases = db.query(BadCase).filter(BadCase.tenant_id == tenant_id).order_by(BadCase.created_at.desc()).limit(20).all()
        
        if len(bad_cases) < 5:
            logger.info("Not enough bad cases to run optimization.")
            return
            
        # 3. Generate improved prompt
        new_prompt = await cls.optimize_prompt(version.system_prompt, bad_cases)
        
        # 4. Create new version (NOT stable yet, needs eval)
        new_version = AIVersion(
            version_name=version_name,
            system_prompt=new_prompt,
            model=version.model,
            is_stable=False
        )
        db.add(new_version)
        db.commit()
        
        return new_version.id

prompt_optimizer = PromptOptimizerService()
