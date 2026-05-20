from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
import json
import logging

from app.models.did_number_mapping import DIDNumberMapping
from app.models.company import Company
from app.models.domain import Domain
from app.models.call_flow import CallFlow
from app.models.knowledge_chunk import KnowledgeChunk
from app.kafka.producer import publish_event
from app.kafka.topics import CALL_AUDIO_RAW
from app.core.redis import redis_client

logger = logging.getLogger(__name__)

class CallOrchestrator:
    @staticmethod
    async def handle_incoming_call(db: AsyncSession, call_id: UUID, phone_number: str):
        """
        Orchestrates the initial lookup and setup for an incoming call.
        Flow: DID -> Company -> Domain -> Active Flow -> KB -> Kafka
        """
        try:
            # 1. DID Lookup
            query = select(DIDNumberMapping).where(DIDNumberMapping.phone_number == phone_number)
            result = await db.execute(query)
            mapping = result.scalar_one_or_none()
            
            if not mapping:
                logger.error(f"DID mapping not found for number: {phone_number}")
                return False

            company_id = mapping.company_id
            domain_id = mapping.domain_id

            # 2. Company Lookup & Config Cache
            query = select(Company).where(Company.id == company_id)
            result = await db.execute(query)
            company = result.scalar_one_or_none()
            if company:
                company_config = {"id": str(company.id), "name": company.company_name}
                await redis_client.set(f"company:config:{company_id}", json.dumps(company_config))

            # 3. Domain Lookup & Config Cache
            query = select(Domain).where(Domain.id == domain_id)
            result = await db.execute(query)
            domain = result.scalar_one_or_none()
            if domain:
                domain_config = {"id": str(domain.id), "domain_name": domain.domain_name}
                await redis_client.set(f"domain:config:{domain_id}", json.dumps(domain_config))

            # 4. Active Flow Lookup
            query = select(CallFlow).where(CallFlow.domain_id == domain_id, CallFlow.is_active == True)
            result = await db.execute(query)
            flow = result.scalar_one_or_none()
            if flow:
                await redis_client.set(f"call:flow:{call_id}", str(flow.id))

            # 5. Fetch Knowledge Base Chunks (Simplified for now)
            query = select(KnowledgeChunk).where(KnowledgeChunk.company_id == company_id).limit(5)
            result = await db.execute(query)
            chunks = result.scalars().all()
            kb_context = [chunk.chunk_content for chunk in chunks]

            # 6. Save Initial State in Redis
            call_state = {
                "call_id": str(call_id),
                "company_id": str(company_id),
                "domain_id": str(domain_id),
                "status": "initializing",
                "phone_number": phone_number,
                "kb_context": kb_context
            }
            await redis_client.set(f"call:state:{call_id}", json.dumps(call_state))

            # 7. Start the chain by publishing to call.audio.raw
            # In a real scenario, this would contain the initial greeting or wait for first audio chunk
            publish_event(CALL_AUDIO_RAW, {
                "call_id": str(call_id),
                "company_id": str(company_id),
                "domain_id": str(domain_id),
                "timestamp": "now"
            })

            return True

        except Exception as e:
            logger.error(f"Error in CallOrchestrator: {e}")
            return False
