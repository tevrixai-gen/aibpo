from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.controllers.ai_agent_controller import AIAgentController
from app.db.database import get_db
from app.schemas.ai_agent_schema import (
    AgentCreateRequest,
    AgentPromptCreateRequest,
    AgentLanguageCreateRequest,
    AgentProductsAttachRequest,
    AgentEscalationsAttachRequest
)

router = APIRouter(prefix="/agents", tags=["Agents"])

FAKE_COMPANY_ID = "11111111-1111-1111-1111-111111111111"


@router.post("")
async def create_agent(
    payload: AgentCreateRequest,
    db: AsyncSession = Depends(get_db)
):
    return await AIAgentController.create_agent(
        db=db,
        company_id=FAKE_COMPANY_ID,
        payload=payload
    )


@router.post("/{agent_id}/prompts")
async def add_prompt(
    agent_id: str,
    payload: AgentPromptCreateRequest,
    db: AsyncSession = Depends(get_db)
):
    return await AIAgentController.add_prompt(
        db=db,
        agent_id=agent_id,
        payload=payload
    )


@router.post("/{agent_id}/languages")
async def add_language(
    agent_id: str,
    payload: AgentLanguageCreateRequest,
    db: AsyncSession = Depends(get_db)
):
    return await AIAgentController.add_language(
        db=db,
        agent_id=agent_id,
        payload=payload
    )


@router.post("/{agent_id}/products")
async def attach_products(
    agent_id: str,
    payload: AgentProductsAttachRequest,
    db: AsyncSession = Depends(get_db)
):
    return await AIAgentController.attach_products(
        db=db,
        agent_id=agent_id,
        payload=payload
    )


@router.post("/{agent_id}/escalations")
async def attach_escalations(
    agent_id: str,
    payload: AgentEscalationsAttachRequest,
    db: AsyncSession = Depends(get_db)
):
    return await AIAgentController.attach_escalations(
        db=db,
        agent_id=agent_id,
        payload=payload
    )


@router.get("/{agent_id}")
async def get_agent(
    agent_id: str,
    db: AsyncSession = Depends(get_db)
):
    return await AIAgentController.get_agent(
        db=db,
        agent_id=agent_id
    )