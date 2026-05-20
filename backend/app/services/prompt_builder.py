# services/prompt_builder.py

def build_prompt(agent: dict, context: str, memory: list, user_input: str):
    """
    FAANG-level Token-Aware Prompt Builder.
    Focuses on high-relevance context and strict rule enforcement.
    """
    # Only use the last 3 turns for the immediate prompt context to keep latency low
    trimmed_memory = memory[-3:]
    
    memory_str = ""
    for turn in trimmed_memory:
        if "user" in turn:
            memory_str += f"Customer: {turn['user']}\n"
        if "ai" in turn:
            memory_str += f"Agent: {turn['ai']}\n"

    return f"""
SYSTEM ROLE:
{agent.get('system_prompt', 'You are a helpful AI Assistant.')}

AGENT GOAL:
{agent.get('goal', 'Assist the customer with their inquiry.')}

TONE:
{agent.get('tone', 'professional and friendly')}

STRICT RULES:
{chr(10).join(['- ' + r for r in agent.get('rules', [])]) if agent.get('rules') else 'No specific rules provided.'}

DYNAMIC CONTEXT:
{context}

RECENT CONVERSATION HISTORY:
{memory_str if memory_str else 'No prior history.'}

CURRENT CUSTOMER INPUT:
{user_input}

AGENT RESPONSE:
"""
