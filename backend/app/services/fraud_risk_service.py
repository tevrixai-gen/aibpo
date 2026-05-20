import logging
from app.core.redis import redis_client

logger = logging.getLogger(__name__)

class FraudRiskService:
    """
    Real-Time Fraud Engine: Detects spam, bot/auto-dial abuse, and repeated failures.
    Extremely fast execution using Redis (<5ms).
    """

    @staticmethod
    async def get_call_count(phone: str) -> int:
        count = await redis_client.get(f"calls:{phone}")
        return int(count) if count else 0

    @staticmethod
    async def increment_call(phone: str):
        await redis_client.incr(f"calls:{phone}")
        await redis_client.expire(f"calls:{phone}", 3600)  # 1 hour window

    @staticmethod
    async def calculate_risk(phone: str, failed_attempts: int, duration: float) -> int:
        score = 0
        call_count = await FraudRiskService.get_call_count(phone)

        if call_count > 10:
            score += 40

        if failed_attempts > 3:
            score += 30

        if duration > 0 and duration < 5:
            score += 20

        return score

    @staticmethod
    def fraud_decision(score: int) -> str:
        if score > 70:
            return "block"
        elif score > 40:
            return "limit"
        return "allow"

    @staticmethod
    async def check_fraud(phone: str, failed_attempts: int, duration: float = 0.0) -> dict:
        await FraudRiskService.increment_call(phone)
        score = await FraudRiskService.calculate_risk(phone, failed_attempts, duration)
        decision = FraudRiskService.fraud_decision(score)
        
        return {
            "risk_score": score,
            "decision": decision
        }
