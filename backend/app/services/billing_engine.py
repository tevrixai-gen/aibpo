COST_PER_MINUTE = 0.5
COST_PER_TOKEN = 0.0001

def calculate_cost(minutes: float, tokens: int) -> float:
    return (minutes * COST_PER_MINUTE) + (tokens * COST_PER_TOKEN)
