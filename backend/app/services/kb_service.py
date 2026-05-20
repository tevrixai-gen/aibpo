# services/kb_service.py

import uuid
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy import select, update, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.kb_version import KnowledgeBaseVersion, KBVersionStatus
from app.models.company import Company
from app.models.knowledge_base import KnowledgeBase
from app.services.embedding_service import embedding_service
from app.services.vector_search_service import VectorSearchService

logger = logging.getLogger(__name__)

class KBService:
    @staticmethod
    async def create_version(
        db: AsyncSession, 
        company_id: uuid.UUID, 
        version_name: str, 
        structured_data: Optional[Dict[str, Any]] = None
    ) -> KnowledgeBaseVersion:
        """
        Phase 1: Create a new KB version (Draft).
        Stores structured data (industry, offerings, etc.)
        """
        new_version = KnowledgeBaseVersion(
            company_id=company_id,
            version_name=version_name,
            status=KBVersionStatus.DRAFT,
            structured_data=structured_data
        )
        db.add(new_version)
        await db.flush()
        return new_version

    @staticmethod
    async def get_version(db: AsyncSession, version_id: uuid.UUID) -> Optional[KnowledgeBaseVersion]:
        result = await db.execute(select(KnowledgeBaseVersion).where(KnowledgeBaseVersion.id == version_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_active_version(db: AsyncSession, company_id: uuid.UUID) -> Optional[KnowledgeBaseVersion]:
        company_result = await db.execute(select(Company).where(Company.id == company_id))
        company = company_result.scalar_one_or_none()
        if company and company.active_kb_version_id:
            return await KBService.get_version(db, company.active_kb_version_id)
        return None

    @staticmethod
    async def set_status(db: AsyncSession, version_id: uuid.UUID, status: KBVersionStatus):
        await db.execute(
            update(KnowledgeBaseVersion)
            .where(KnowledgeBaseVersion.id == version_id)
            .values(status=status)
        )

    @staticmethod
    async def publish_version(db: AsyncSession, company_id: uuid.UUID, version_id: uuid.UUID):
        """
        Phase 4: Move testing version to LIVE.
        Updates company's active_kb_version_id.
        """
        # 1. Verify version is ready
        version = await KBService.get_version(db, version_id)
        if not version:
            raise ValueError("Version not found")
        
        # 2. Deactivate previous live version
        await db.execute(
            update(KnowledgeBaseVersion)
            .where(KnowledgeBaseVersion.company_id == company_id)
            .where(KnowledgeBaseVersion.status == KBVersionStatus.LIVE)
            .values(status=KBVersionStatus.ARCHIVED, is_active=False)
        )

        # 3. Set new version to LIVE
        version.status = KBVersionStatus.LIVE
        version.is_active = True
        version.published_at = datetime.utcnow()

        # 4. Update company pointer
        await db.execute(
            update(Company)
            .where(Company.id == company_id)
            .values(active_kb_version_id=version_id)
        )
        
        await db.commit()
        return version

    @staticmethod
    async def rollback(db: AsyncSession, company_id: uuid.UUID):
        """
        Emergency Rollback: Revert to the previous live version.
        """
        # Find the most recent archived version that was once live
        result = await db.execute(
            select(KnowledgeBaseVersion)
            .where(KnowledgeBaseVersion.company_id == company_id)
            .where(KnowledgeBaseVersion.status == KBVersionStatus.ARCHIVED)
            .order_by(desc(KnowledgeBaseVersion.published_at))
            .limit(1)
        )
        previous_version = result.scalar_one_or_none()
        
        if not previous_version:
            raise ValueError("No previous version found for rollback")
            
        return await KBService.publish_version(db, company_id, previous_version.id)

kb_service = KBService()
