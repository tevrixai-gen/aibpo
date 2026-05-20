from app.models.billing import BillingUsage
from app.core.database import SessionLocal
from app.services.billing_engine import calculate_cost

def generate_invoice(company_id: str, minutes: float, tokens: int) -> float:
    cost = calculate_cost(minutes, tokens)

    db = SessionLocal()
    try:
        usage = BillingUsage(
            id=f"inv_{company_id}",
            company_id=company_id,
            minutes_used=minutes,
            tokens_used=tokens,
            cost=cost
        )

        db.add(usage)
        db.commit()
    finally:
        db.close()

    return cost
