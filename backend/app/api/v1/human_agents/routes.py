# app/api/v1/human_agents/routes.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.human_agent import HumanAgent

router = APIRouter(prefix="/human-agents", tags=["Human Agents"])

@router.post("")
def create_human_agent(payload: dict, db: Session = Depends(get_db)):
    """POST /api/v1/human-agents"""
    agent = HumanAgent(
        company_id=payload["company_id"],
        full_name=payload["full_name"],
        email=payload.get("email"),
        phone_number=payload.get("phone_number"),
        role=payload.get("role"),
        languages=payload.get("languages", []),
        sip_extension=payload.get("sip_extension"),
        max_concurrent_calls=payload.get("max_concurrent_calls", 3),
        status="available"
    )
    db.add(agent)
    db.commit()
    db.refresh(agent)

    return {
        "success": True,
        "message": "Human agent created successfully",
        "data": {"agent_id": str(agent.id)}
    }

@router.get("")
def list_human_agents(db: Session = Depends(get_db)):
    """GET /api/v1/human-agents"""
    agents = db.query(HumanAgent).all()
    return {
        "success": True,
        "data": [
            {
                "agent_id": str(a.id),
                "full_name": a.full_name,
                "status": a.status,
                "languages": a.languages or [],
                "sip_extension": a.sip_extension
            }
            for a in agents
        ]
    }
