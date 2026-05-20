# services/kb_validation_service.py

from typing import Dict, Any, Tuple

class KBValidationService:
    @staticmethod
    def validate_structured_data(data: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Enforce Phase 1 rules: Mandatory fields for FAANG-level accuracy.
        """
        if not data:
            return False, "Structured data is missing"

        required_fields = ["industry", "offerings", "eligibility", "benefits", "rejection_reasons"]
        
        for field in required_fields:
            if field not in data or not data[field]:
                return False, f"Missing required structured field: {field}"
            
            if isinstance(data[field], list) and len(data[field]) == 0:
                return False, f"Empty list for required field: {field}"
                
        return True, "Validation successful"

kb_validation_service = KBValidationService()
