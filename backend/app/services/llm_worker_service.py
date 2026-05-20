from app.workers.llm_worker import LLMWorker

class LLMWorkerService:

    @staticmethod
    async def generate_response(prompt, context=None):
        return await LLMWorker.process(prompt, context)
