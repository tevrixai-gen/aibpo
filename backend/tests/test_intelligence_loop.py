# tests/test_intelligence_loop.py
import asyncio
import uuid
import sys
import os

# Add the project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.rag_pipeline_service import RAGPipelineService
from app.db.session import SessionLocal
from app.models.ai_optimization import AIInteractionLog, AIEvaluation

async def test_loop():
    db = SessionLocal()
    tenant_id = str(uuid.uuid4())
    
    print(f"🚀 Starting Intelligence Loop Test for tenant: {tenant_id}")
    
    # 1. Execute RAG Pipeline
    # This should trigger logging and async evaluation
    result = await RAGPipelineService.execute(
        db=db,
        company_id=tenant_id,
        user_message="How do I apply for a loan?",
        system_prompt="You are a helpful loan officer.",
        model="gpt-4o-mini"
    )
    
    print(f"✅ RAG Response: {result['response'][:50]}...")
    print(f"✅ Log ID: {result['log_id']}")
    
    # Wait for async evaluation to finish
    print("⏳ Waiting for async evaluation...")
    await asyncio.sleep(5)
    
    # 2. Verify Log Entry
    log = db.query(AIInteractionLog).filter(AIInteractionLog.id == result['log_id']).first()
    if log:
        print(f"✅ Log entry found in DB: {log.id}")
    else:
        print("❌ Log entry NOT found!")

    # 3. Verify Evaluation
    eval_entry = db.query(AIEvaluation).filter(AIEvaluation.log_id == result['log_id']).first()
    if eval_entry:
        print(f"✅ Evaluation found! Score: {eval_entry.score}, Reason: {eval_entry.reason}")
    else:
        print("❌ Evaluation NOT found! (Wait a bit longer or check llm_client)")

    db.close()

if __name__ == "__main__":
    asyncio.run(test_loop())
