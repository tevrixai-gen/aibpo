from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.controllers.knowledge_controller import KnowledgeController
from app.db.database import get_db
from app.schemas.knowledge_schema import (
    KnowledgeSearchRequest,
    FAQCreateRequest,
    ProductCreateRequest,
    ComplianceRuleCreateRequest,
    EscalationRuleCreateRequest
)

router = APIRouter(prefix="/knowledge", tags=["Knowledge"])

FAKE_COMPANY_ID = "11111111-1111-1111-1111-111111111111"
FAKE_USER_ID = "22222222-2222-2222-2222-222222222222"


@router.post("/files/upload")
async def upload_file(
    file: UploadFile = File(...),
    category: str = Form(...),
    namespace: str = Form(...),
    file_type: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    return await KnowledgeController.upload_file(
        db=db,
        company_id=FAKE_COMPANY_ID,
        user_id=FAKE_USER_ID,
        file=file,
        category=category,
        namespace=namespace,
        file_type=file_type
    )


@router.post("/files/{knowledge_file_id}/process")
async def process_file(
    knowledge_file_id: str,
    db: AsyncSession = Depends(get_db)
):
    return await KnowledgeController.process_file(
        db=db,
        knowledge_file_id=knowledge_file_id
    )


@router.post("/search")
async def search_knowledge(
    payload: KnowledgeSearchRequest,
    db: AsyncSession = Depends(get_db)
):
    return await KnowledgeController.search_knowledge(
        db=db,
        query=payload.query,
        namespace=payload.namespace,
        top_k=payload.top_k
    )


@router.post("/faqs")
async def create_faq(
    payload: FAQCreateRequest,
    db: AsyncSession = Depends(get_db)
):
    return await KnowledgeController.create_faq(
        db=db,
        company_id=FAKE_COMPANY_ID,
        payload=payload
    )


@router.post("/products")
async def create_product(
    payload: ProductCreateRequest,
    db: AsyncSession = Depends(get_db)
):
    return await KnowledgeController.create_product(
        db=db,
        company_id=FAKE_COMPANY_ID,
        payload=payload
    )


@router.post("/compliance-rules")
async def create_compliance_rule(
    payload: ComplianceRuleCreateRequest,
    db: AsyncSession = Depends(get_db)
):
    return await KnowledgeController.create_compliance_rule(
        db=db,
        company_id=FAKE_COMPANY_ID,
        payload=payload
    )


@router.post("/escalation-rules")
async def create_escalation_rule(
    payload: EscalationRuleCreateRequest,
    db: AsyncSession = Depends(get_db)
):
    return await KnowledgeController.create_escalation_rule(
        db=db,
        company_id=FAKE_COMPANY_ID,
        payload=payload
    )