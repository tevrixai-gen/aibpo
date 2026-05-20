import logging
from app.services.llm_client import call_llm

logger = logging.getLogger(__name__)

class CallScoringService:
    """
    AI Call Scoring (Quality Analysis)
    Scores communication quality, customer satisfaction, and conversion probability asynchronously after call ends.
    """

    @staticmethod
    async def score_call(transcript: str) -> str:
        prompt = f"""
        Analyze this call:
        {transcript}

        Return a JSON structure with:
        - quality_score (0-100)
        - sentiment (positive/neutral/negative)
        - conversion_score (0-100)
        - summary
        """
        result = await call_llm(prompt)
        return result

    @staticmethod
    def fast_score(transcript: str) -> dict:
        """Fast fallback mode without hitting LLM."""
        score = 50
        text = transcript.lower()

        if "thank you" in text or "great" in text or "helpful" in text:
            score += 20
            sentiment = "positive"
        elif "angry" in text or "bad" in text or "terrible" in text:
            score -= 30
            sentiment = "negative"
        else:
            sentiment = "neutral"

        # bound score
        score = max(0, min(100, score))

        return {
            "quality_score": score,
            "sentiment": sentiment,
            "conversion_score": score,
            "summary": "Fast scoring summary generated."
        }
