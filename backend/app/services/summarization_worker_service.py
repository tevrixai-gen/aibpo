from app.workers.summarization_worker import SummarizationWorker

class SummarizationWorkerService:

    @staticmethod
    async def summarize_call(transcript):
        return await SummarizationWorker.process(transcript)
