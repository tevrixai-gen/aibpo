import asyncio
import logging

logger = logging.getLogger(__name__)

def predict_next(intent: str, partial_text: str) -> list[str]:
    if intent == "loan_query":
        return ["emi", "interest rate", "tenure", "eligibility"]
    if intent == "support":
        return ["refund", "status", "agent transfer"]
    return []

async def prefetch_context(company_id: str, topics: list[str]) -> str:
    # Fetch KB chunks for predicted topics (vector + keyword)
    logger.info(f"Prefetching context for company {company_id} topics: {topics}")
    await asyncio.sleep(0.05) # mock db call
    return f"Context for {', '.join(topics)}"
