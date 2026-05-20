# app/workers/summarization_worker.py

class SummarizationWorker:

    async def summarize_call(self, transcript: str):
        return {
            "summary": "Customer asked for insurance premium pricing and EMI options."
        }