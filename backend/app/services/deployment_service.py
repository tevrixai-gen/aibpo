import random
import logging
import uuid
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.models.ai_optimization import AIVersion, EvalDataset
from app.services.llm_client import call_llm
from app.services.evaluator_service import evaluator_service

logger = logging.getLogger(__name__)

class DeploymentService:
    """
    FAANG: Controlled deployment and evaluation harness.
    Implements Canary releases and Regression testing.
    """
    
    @staticmethod
    def get_active_version(db: Session, canary_percentage: float = 0.1) -> AIVersion:
        """
        Implements Canary Routing logic.
        """
        stable = db.query(AIVersion).filter(AIVersion.is_stable == True).first()
        
        # If we have a newer version being tested (canary)
        latest = db.query(AIVersion).order_by(AIVersion.created_at.desc()).first()
        
        if latest and stable and latest.id != stable.id:
            if random.random() < canary_percentage:
                logger.info(f"Canary Routing: Using version {latest.version_name}")
                return latest
                
        return stable

    @staticmethod
    async def run_eval_harness(db: Session, version_id: uuid.UUID) -> Dict[str, Any]:
        """
        Runs a version against a fixed dataset to prevent regression.
        """
        version = db.query(AIVersion).filter(AIVersion.id == version_id).first()
        dataset = db.query(EvalDataset).all()
        
        if not dataset:
            logger.warning("No evaluation dataset found.")
            return {"avg_score": 0.0, "status": "no_data"}
            
        results = []
        for item in dataset:
            # Simulate interaction with the specific prompt version
            # In a real system, you'd use a specific model/prompt combo
            response = await call_llm(f"{version.system_prompt}\n\nUSER: {item.input_text}")
            
            # Use evaluator to score
            eval_result = await evaluator_service.evaluate_interaction(
                db, 
                log_id=None, # Harness runs don't necessarily log to ai_logs
                input_text=item.input_text,
                response_text=response,
                context_text=None
            )
            results.append(eval_result["score"])
            
        avg_score = sum(results) / len(results)
        return {
            "version_name": version.version_name,
            "avg_score": avg_score,
            "sample_size": len(dataset),
            "status": "passed" if avg_score > 0.8 else "failed"
        }

    @staticmethod
    def promote_to_stable(db: Session, version_id: uuid.UUID):
        # 1. Unset current stable
        db.query(AIVersion).filter(AIVersion.is_stable == True).update({"is_stable": False})
        # 2. Set new stable
        db.query(AIVersion).filter(AIVersion.id == version_id).update({"is_stable": True})
        db.commit()
        logger.info(f"Version {version_id} promoted to STABLE.")

deployment_service = DeploymentService()
