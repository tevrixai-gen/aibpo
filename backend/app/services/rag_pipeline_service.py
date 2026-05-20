import time
import asyncio
import logging
import uuid
from typing import Optional

from app.services.embedding_service import embedding_service
from app.services.vector_search_service import VectorSearchService
from app.services.agent_prompt_builder_service import AgentPromptBuilderService
from app.services.query_rewriter import query_rewriter
from app.services.semantic_cache_service import semantic_cache
from app.services.reranker import reranker
from app.services.llm_client import call_llm
from app.services.metrics_service import metrics_service
from app.services.ai_logger_service import ai_logger
from app.services.evaluator_service import evaluator_service
from app.services.deployment_service import deployment_service
from app.services.bandit_service import prompt_bandit, model_bandit
from app.services.evaluator_service import evaluator_service
from app.services.deployment_service import deployment_service
from app.core.config import settings

logger = logging.getLogger(__name__)

class RAGPipelineService:
    """
    FAANG-level RAG Orchestrator:
    - Smart Query Rewriting
    - Multi-layer Semantic Caching
    - Hybrid Search (Vector + Keyword)
    - Reranking Layer
    - Time-budgeted Execution
    - Full Observability
    - **Intelligence Optimization Loop** (Logging, Eval, Canary)
    - **Online Learning** (Multi-armed Bandit)
    """

    @staticmethod
    async def execute(
        db,
        company_id: str,
        user_message: str,
        system_prompt: str,
        model: str = None
    ):
        start_time = time.time()
        company_uuid = uuid.UUID(company_id) if isinstance(company_id, str) else company_id
        
        # 0. Policy Selection (Bandit)
        # Choose which variant to test: Stable vs Canary
        stable_version = db.query(AIVersion).filter(AIVersion.is_stable == True).first()
        latest_version = db.query(AIVersion).order_by(AIVersion.created_at.desc()).first()
        
        active_version = stable_version
        if latest_version and stable_version and latest_version.id != stable_version.id:
            # Bandit chooses between versions
            chosen_version_name = await prompt_bandit.choose_arm([
                str(stable_version.id), 
                str(latest_version.id)
            ])
            active_version = db.query(AIVersion).filter(AIVersion.id == chosen_version_name).first()

        if active_version:
            system_prompt = active_version.system_prompt
            model = active_version.model or model or settings.OPENAI_MODEL
            version_id = str(active_version.id)
        else:
            model = model or settings.OPENAI_MODEL
            version_id = "stable_default"

        # 1. Query Rewriting (Budget: 200ms)
        try:
            rewritten_query = await asyncio.wait_for(
                query_rewriter.rewrite(user_message, company_id),
                timeout=0.2
            )
        except asyncio.TimeoutError:
            logger.warning("Query rewriter timed out, using original query")
            rewritten_query = user_message

        # 2. Semantic Cache Check (Budget: 100ms)
        try:
            cached_response = await asyncio.wait_for(
                semantic_cache.get(company_id, rewritten_query, model),
                timeout=0.1
            )
            if cached_response:
                latency_ms = (time.time() - start_time) * 1000
                metrics_service.track_rag_execution(
                    tenant_id=company_id,
                    latency_ms=latency_ms,
                    model=model,
                    cache_hit=True
                )
                return {
                    "response": cached_response,
                    "cache_hit": True,
                    "latency_ms": latency_ms,
                    "version_id": version_id
                }
        except Exception as e:
            logger.error(f"Cache check failed: {e}")

        # 3. Hybrid Search & Retrieval (Budget: 800ms)
        try:
            docs = await asyncio.wait_for(
                VectorSearchService.search(company_id, rewritten_query, top_k=10),
                timeout=0.8
            )
        except asyncio.TimeoutError:
            logger.error("Hybrid search timed out")
            docs = []
        
        # 4. Reranking (Budget: 300ms)
        try:
            top_docs = await asyncio.wait_for(
                reranker.rerank(rewritten_query, docs, top_k=3),
                timeout=0.3
            )
        except Exception as e:
            logger.warning(f"Reranking failed: {e}")
            top_docs = docs[:3] if docs else []

        # 5. Prompt Construction
        final_prompt = await AgentPromptBuilderService.build_prompt(
            system_prompt=system_prompt,
            retrieved_chunks=top_docs,
            user_message=rewritten_query
        )

        # 6. LLM Generation
        response = await call_llm(final_prompt)

        # 7. Update Cache (Async/Fire-and-forget)
        if response:
            asyncio.create_task(
                semantic_cache.set(company_id, rewritten_query, model, response)
            )

        latency_ms = (time.time() - start_time) * 1000
        
        # 8. Intelligence Loop: Log & Eval & Learn (Async)
        context_text = "\n".join(top_docs)
        log_id = ai_logger.log_interaction(
            db=db,
            tenant_id=company_uuid,
            input_text=rewritten_query,
            response_text=response,
            context_text=context_text,
            model=model,
            latency_ms=int(latency_ms),
            version_id=version_id
        )
        
        if log_id:
            # Trigger async evaluation and bandit update
            async def evaluate_and_learn():
                result = await evaluator_service.evaluate_interaction(
                    db=db,
                    log_id=log_id,
                    input_text=rewritten_query,
                    response_text=response,
                    context_text=context_text
                )
                
                # UPDATE BANDIT with the reward (score)
                if version_id != "stable_default":
                    await prompt_bandit.update_reward(version_id, result["score"])

            asyncio.create_task(evaluate_and_learn())
        
        # 9. Track Metrics
        metrics_service.track_rag_execution(
            tenant_id=company_id,
            latency_ms=latency_ms,
            model=model,
            cache_hit=False
        )

        return {
            "response": response,
            "chunks": top_docs,
            "latency_ms": latency_ms,
            "cache_hit": False,
            "version_id": version_id,
            "log_id": str(log_id) if log_id else None
        }