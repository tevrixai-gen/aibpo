# services/llm_worker.py

import logging
from app.services.memory import get_memory, save_memory
from app.services.prompt_builder import build_prompt
from app.services.llm_client import call_llm
from app.services.router import select_model
from app.core.circuit_breaker import CircuitBreaker

logger = logging.getLogger(__name__)

class LLMWorker:
    def __init__(self):
        self.breaker = CircuitBreaker(failure_threshold=5, recovery_time=30)

    async def generate_response(
        self, 
        call_id: str, 
        user_input: str,
        agent: dict = None,
        agent_config: dict = None,
        context: str = "",
        company_id: str = None,
        **kwargs
    ):
        if not self.breaker.can_execute():
            logger.error(f"Circuit Breaker Open. Rejecting request for call {call_id}")
            return "Our systems are currently under high load. Please hold for a moment."

        try:
            # 1. Fetch conversation history
            memory = await get_memory(call_id)

            # 2. Build the context-aware prompt
            # Normalize agent config
            config = agent_config or agent or {}
            
            prompt = build_prompt(config, context, memory, user_input)

            # 3. Execute LLM call
            response = await call_llm(prompt)

            # 4. Update memory
            new_memory = memory + [{"user": user_input}, {"ai": response}]
            await save_memory(call_id, new_memory)

            self.breaker.record_success()
            return response

        except Exception as e:
            self.breaker.record_failure()
            logger.error(f"LLM Worker Error for call {call_id}: {str(e)}")
            return "I apologize, I'm having trouble processing that right now."

llm_worker = LLMWorker()
generate_response = llm_worker.generate_response
