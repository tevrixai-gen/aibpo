from app.workers.sentiment_worker import SentimentWorker

class SentimentWorkerService:

    @staticmethod
    async def analyze_sentiment(text):
        return await SentimentWorker.process(text)
