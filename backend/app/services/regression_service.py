# app/services/regression_service.py
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class RegressionService:
    """
    FAANG: Quality Gate. Ensures new versions do not degrade system performance.
    """
    
    def __init__(self, quality_threshold: float = 0.75, max_regression_dip: float = 0.05):
        self.quality_threshold = quality_threshold
        self.max_regression_dip = max_regression_dip

    def validate_new_version(self, new_score: float, baseline_score: float) -> Dict[str, Any]:
        """
        Check if the new version is safe to deploy.
        """
        is_safe = True
        reason = "Passed all checks."

        # 1. Minimum Quality Check
        if new_score < self.quality_threshold:
            is_safe = False
            reason = f"Quality score {new_score:.2f} is below threshold {self.quality_threshold}."

        # 2. Regression Check
        if new_score < (baseline_score - self.max_regression_dip):
            is_safe = False
            reason = f"Regression detected: New score {new_score:.2f} is significantly lower than baseline {baseline_score:.2f}."

        return {
            "is_safe": is_safe,
            "reason": reason,
            "new_score": new_score,
            "baseline_score": baseline_score
        }

regression_service = RegressionService()
