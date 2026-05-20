# api/rag.py

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.services.vector_search_service import search_knowledge
from app.services.llm_worker import llm_worker # Using the worker we built earlier
from app.core.security import get_current_active_user
from app.models.user import User

router = APIRouter(prefix="/rag", tags=["AI - RAG"])

class RagRequest(BaseModel):
    call_id: str
    input: str
    agent_config: dict # Includes system_prompt, rules, etc.

@router.post("/respond")
async def rag_response(
    payload: RagRequest,
    current_user: User = Depends(get_current_active_user)
):
    """
    FAANG: Production RAG endpoint.
    Retrieves context from Knowledge Base and generates AI response.
    """
    company_id = str(current_user.company_id)
    
    # 1. Retrieve Context (Vector Search)
    context_chunks = await search_knowledge(company_id, payload.input)
    context_text = "\n".join(context_chunks)
    
    # 2. Build Augmented Prompt
    augmented_config = payload.agent_config.copy()
    if context_chunks:
        augmented_config["system_prompt"] += f"\n\nKNOWLEDGE BASE CONTEXT:\n{context_text}"
        augmented_config["system_prompt"] += "\n\nOnly use the above context to answer. If not found, say you don't know."

    # 3. Generate Response via LLM Worker (handles memory, retries, etc.)
    response = await llm_worker.generate_response(
        call_id=payload.call_id,
        company_id=company_id,
        agent_config=augmented_config,
        user_input=payload.input
    )
    
    return {
        "success": True,
        "response": response,
        "context_used": len(context_chunks) > 0
    }
