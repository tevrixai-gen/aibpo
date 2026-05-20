# app/services/ranking_dataset_service.py
import uuid
import logging
from typing import List, Tuple
from sqlalchemy.orm import Session
from app.models.ai_optimization import AIInteractionLog, UserFeedback, BadCase
from sqlalchemy import text

logger = logging.getLogger(__name__)

class RankingDatasetService:
    """
    FAANG: Builds pairwise ranking datasets (Preferred vs Rejected).
    Used for offline evaluation and future RLHF fine-tuning.
    """
    
    @staticmethod
    async def generate_pairs(db: Session, min_rating_gap: int = 2) -> List[Tuple[str, str, str]]:
        """
        Generates (query, preferred_response, rejected_response) pairs.
        """
        # Fetch logs with high and low ratings for the same queries
        # This is a simplified version of the logic
        query = text("""
            SELECT l1.input_text, l1.response_text as preferred, l2.response_text as rejected
            FROM ai_interaction_logs l1
            JOIN user_feedback f1 ON f1.log_id = l1.id
            JOIN ai_interaction_logs l2 ON l2.input_text = l1.input_text AND l2.id != l1.id
            JOIN user_feedback f2 ON f2.log_id = l2.id
            WHERE f1.rating >= 4 AND f2.rating <= 2
            LIMIT 1000
        """)
        
        result = db.execute(query)
        pairs = [(row[0], row[1], row[2]) for row in result.fetchall()]
        
        logger.info(f"Generated {len(pairs)} ranking pairs from user feedback.")
        return pairs

ranking_dataset_service = RankingDatasetService()
