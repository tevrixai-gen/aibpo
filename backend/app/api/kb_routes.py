# api/kb_routes.py

import uuid
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any, List

from app.db.database import get_db
from app.services.kb_service import kb_service
from app.services.kb_pipeline_service import kb_pipeline_service
from app.services.kb_validation_service import kb_validation_service
from app.services.vector_search_service import VectorSearchService
from app.models.kb_version import KBVersionStatus
from app.schemas.knowledge_schema import KBVersionCreate, KBProcessingRequest

router = APIRouter(prefix="/kb", tags=["Knowledge Base"])

@router.post("/version")
async def create_kb_version(
    req: KBVersionCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Phase 1: Create a new KB version draft with structured data.
    Allows company to add Industry, Basic offerings, and Target audience before verification.
    """
    structured_dict = req.structured_data.dict()
    valid, msg = kb_validation_service.validate_structured_data(structured_dict)
    if not valid:
        raise HTTPException(status_code=400, detail=msg)

    version = await kb_service.create_version(db, req.company_id, req.version_name, structured_dict)
    await db.commit()
    return {"version_id": version.id, "status": version.status}

@router.post("/process/{version_id}")
async def process_kb_version(
    version_id: uuid.UUID,
    req: KBProcessingRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    Phase 2: After Signup - Before Admin Approval.
    Allow early KB upload. Triggers async processing pipeline.
    """
    version = await kb_service.get_version(db, version_id)
    if not version:
        raise HTTPException(status_code=404, detail="Version not found")
        
    background_tasks.add_task(
        kb_pipeline_service.process_kb_version,
        version.company_id,
        version_id,
        req.text_data
    )
    
    return {"message": "Processing started", "version_id": version_id}

@router.get("/sandbox/query")
async def query_sandbox(
    company_id: uuid.UUID,
    version_id: uuid.UUID,
    query: str,
    top_k: int = 5,
    db: AsyncSession = Depends(get_db)
):
    """
    Phase 3: AI Validation Sandbox.
    Test the KB version before going live.
    """
    version = await kb_service.get_version(db, version_id)
    if not version or version.company_id != company_id:
         raise HTTPException(status_code=404, detail="Version not found")

    results = await VectorSearchService.search(str(company_id), query, top_k=top_k, version_id=str(version_id))
    return {"results": results, "version_id": version_id}

@router.post("/publish/{version_id}")
async def publish_kb_version(
    version_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Phase 4: Admin Verification & Go Live.
    Only after sandbox validation and admin check.
    """
    version = await kb_service.get_version(db, version_id)
    if not version:
        raise HTTPException(status_code=404, detail="Version not found")

    # Final validation before going live
    if version.structured_data:
        valid, msg = kb_validation_service.validate_structured_data(version.structured_data)
        if not valid:
             raise HTTPException(status_code=400, detail=f"Cannot publish: {msg}")

    published_version = await kb_service.publish_version(db, version.company_id, version_id)
    await db.commit()
    return {"message": "KB version is now LIVE", "version_id": published_version.id}

@router.post("/rollback")
async def rollback_kb(
    company_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Instant Rollback: Revert to the previous live version if issues occur.
    """
    try:
        reverted_version = await kb_service.rollback(db, company_id)
        await db.commit()
        return {"message": "Rollback successful", "active_version_id": reverted_version.id}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
