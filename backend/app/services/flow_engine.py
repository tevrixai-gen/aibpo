def get_next_step(flow: dict, current_step: str, user_input: str) -> str:
    """
    Determine the next step in the call flow based on user input.
    """
    if not flow:
        return current_step
        
    step = flow.get(current_step)
    if not step:
        return current_step

    # Simple rule engine: check conditions
    user_input_lower = user_input.lower()
    for condition in step.get("conditions", []):
        if condition.get("match") in user_input_lower:
            return condition.get("next")

    # Fallback to default
    return step.get("default_next", current_step)
