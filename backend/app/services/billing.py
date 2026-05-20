from app.services.event_publisher import publish_call_event

def track_call_cost(call_id: str, duration_seconds: float, cost_per_second: float = 0.01) -> float:
    """
    Calculate and track the cost of a call.
    Publishes an event to be processed asynchronously.
    """
    cost = duration_seconds * cost_per_second
    
    publish_call_event(call_id, "COST_TRACK", {
        "duration_seconds": duration_seconds,
        "cost": cost,
        "currency": "USD"
    })
    
    return cost
