import logging

logger = logging.getLogger(__name__)

class CostGuard:
    @staticmethod
    def get_limit(company_id: str) -> float:
        # Fetch from DB / Cache
        return 100.0 # $100 limit for example

    @staticmethod
    def enforce_budget(company_id: str, current_cost: float):
        limit = CostGuard.get_limit(company_id)
        if current_cost > limit:
            logger.critical(f"BUDGET EXCEEDED: Tenant {company_id} hit ${current_cost} > limit ${limit}")
            raise Exception("Cost Budget Exceeded. Call rejected.")
