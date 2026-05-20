import logging

logger = logging.getLogger(__name__)

class SentimentWorker:
    @staticmethod
    async def process_event(payload: dict) -> dict:
        text = payload.get("text", "")
        # Mock sentiment analysis
        logger.info(f"Analyzing sentiment for: {text}")
        
        score = 0.5
        if "angry" in text.lower() or "hate" in text.lower() or "cancel" in text.lower():
            score = 0.1
        elif "love" in text.lower() or "great" in text.lower():
            score = 0.9
            
        return {"sentiment": "positive" if score > 0.5 else "negative" if score < 0.5 else "neutral", "score": score, "text": text}
