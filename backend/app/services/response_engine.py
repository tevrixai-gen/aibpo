from app.services.entity_extractor import EntityExtractor
from app.services.goal_engine import GoalEngine
from app.services.state_manager import StateManager
from app.services.adaptive_ai_router import AdaptiveAIRouter
import logging

logger = logging.getLogger(__name__)

extractor = EntityExtractor()
goal_engine = GoalEngine()

async def call_model(model_name: str, prompt: str) -> str:
    """
    Dispatcher to the specific LLM API.
    """
    if model_name == "phi-3-mini":
        # from app.services.phi_model import phi_generate
        return "I can help with that." # Placeholder for local GPU execution
        
    if "llama" in model_name:
        from app.services.groq_model import llama_generate
        return await llama_generate(prompt, model="70b" if "70b" in model_name else "8b")
        
    if model_name == "gpt-4o":
        from app.services.openai_model import gpt_generate
        return await gpt_generate(prompt)
        
    return "I am processing your request."

async def generate_response(call_id: str, user_text: str, company_config: dict) -> str:
    """
    The Core Intelligence Loop.
    1. Extract -> 2. Update State -> 3. Check Goals -> 4. Route Model -> 5. Generate
    """
    # 1. Extract entities
    entities = extractor.extract(user_text)

    # 2. Update state
    state = await StateManager.update(call_id, entities)

    # 3. Goal-driven question
    next_q = goal_engine.next_step(company_config.get("goal"), state)
    if next_q:
        logger.info(f"Goal Engine overriding LLM: {next_q}")
        return next_q

    # 4. Build prompt with persona + memory
    prompt = f"""
    You are an AI BPO Agent.
    Company: {company_config.get('name')}
    Tone: {company_config.get('tone')}
    Current Known Context: {state}
    
    User Said: {user_text}
    """

    # 5. Route model
    model = AdaptiveAIRouter.route_query(user_text)

    # 6. Generate response
    response = await call_model(model, prompt)
    return response
