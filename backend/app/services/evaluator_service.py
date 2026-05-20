import json
import logging
import uuid
from typing import Dict, Any, Optional
from app.services.llm_client import call_llm
from app.models.ai_optimization import AIEvaluation
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

class EvaluatorService:
    """
    FAANG: LLM-as-a-judge evaluation system.
    Scores interactions based on correctness, helpfulness, and clarity.
    """
    
    @staticmethod
    def build_eval_prompt(input_text: str, response: str, context: Optional[str] = None) -> str:
        return f"""
You are a highly critical AI Quality Evaluator. 

Evaluate the following interaction between a User and an AI Assistant.

CONTEXT PROVIDED TO AI:
{context or "No specific context provided."}

USER INPUT:
{input_text}

AI RESPONSE:
{response}

SCORING CRITERIA (0.0 to 1.0):
1. Correctness: Is the information accurate based on the context?
2. Helpfulness: Does it directly address the user's need?
3. Clarity: Is it easy to understand and professional?

Return a JSON object:
{{
  "score": float,
  "reason": "short explanation of the score"
}}
"""

    @classmethod
    async def evaluate_interaction(
        cls, 
        db: Session,
        log_id: uuid.UUID,
        input_text: str,
        response_text: str,
        context_text: Optional[str] = None
    ) -> Dict[str, Any]:
        prompt = cls.build_eval_prompt(input_text, response_text, context_text)
        
        try:
            # Using a high-quality model for evaluation
            raw_result = await call_llm(prompt)
            # Find the JSON block in the response if LLM adds chatter
            if "{" in raw_result:
                raw_result = raw_result[raw_result.find("{"):raw_result.rfind("}")+1]
            
            result = json.loads(raw_result)
            
            # Store evaluation in DB
            eval_entry = AIEvaluation(
                id=uuid.uuid4(),
                log_id=log_id,
                score=result.get("score", 0.5),
                reason=result.get("reason", "No reason provided"),
                evaluator_model="gpt-4o" # Tracking which model judged it
            )
            db.add(eval_entry)
            db.commit()
            
            return result
        except Exception as e:
            logger.error(f"Evaluation failed: {e}")
            return {"score": 0.5, "reason": f"Evaluation error: {str(e)}"}

evaluator_service = EvaluatorService()
