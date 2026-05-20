# app/api/v1/internal_ai/routes.py

from fastapi import APIRouter
from app.workers.stt_worker import STTWorker
from app.workers.sentiment_worker import SentimentWorker
from app.workers.compliance_worker import ComplianceWorker
from app.workers.llm_worker import LLMWorker
from app.workers.tts_worker import TTSWorker
from app.workers.summarization_worker import SummarizationWorker

router = APIRouter(prefix="/internal", tags=["Internal AI Pipeline"])

@router.post("/stt/transcribe")
async def stt_transcribe(payload: dict):
    """POST /internal/stt/transcribe"""
    result = await STTWorker.process_event(payload)
    return {
        "success": True,
        "data": {
            "transcript": result.get("transcript", ""),
            "language": "en"
        }
    }

@router.post("/sentiment/analyze")
async def sentiment_analyze(payload: dict):
    """POST /internal/sentiment/analyze"""
    result = await SentimentWorker.process_event(payload)
    return {
        "success": True,
        "data": {
            "sentiment": result.get("sentiment", "neutral"),
            "score": result.get("score", 0.5)
        }
    }

@router.post("/compliance/check")
async def compliance_check(payload: dict):
    """POST /internal/compliance/check"""
    result = await ComplianceWorker.process_event(payload)
    return {
        "success": True,
        "data": {
            "risk_detected": not result.get("is_compliant", True),
            "risk_type": result.get("violations", [None])[0] if result.get("violations") else None,
            "severity": "high" if not result.get("is_compliant", True) else "none"
        }
    }

@router.post("/llm/generate")
async def llm_generate(payload: dict):
    """POST /internal/llm/generate"""
    result = await LLMWorker.process_event(payload)
    return {
        "success": True,
        "data": {
            "text": result.get("response_text", ""),
            "intent": "general_inquiry",
            "confidence": 0.92
        }
    }

@router.post("/tts/generate")
async def tts_generate(payload: dict):
    """POST /internal/tts/generate"""
    result = await TTSWorker.process_event(payload)
    return {
        "success": True,
        "data": {
            "audio_url": result.get("audio_url", "")
        }
    }

@router.post("/tts/stream")
async def tts_stream(payload: dict):
    """POST /internal/tts/stream"""
    # Placeholder for streaming audio chunks to caller
    return {
        "success": True,
        "message": "Audio streamed successfully"
    }

@router.post("/summary/generate")
async def summary_generate(payload: dict):
    """POST /internal/summary/generate"""
    call_id = payload.get("call_id")
    full_transcript = payload.get("full_transcript", "")
    # Placeholder for summarization
    return {
        "success": True,
        "data": {
            "summary": f"Summary of call {call_id}: {full_transcript[:100]}",
            "follow_up_required": False
        }
    }

@router.post("/workers/register")
async def internal_register_worker(payload: dict):
    """POST /internal/workers/register"""
    from app.db.session import get_db
    from app.services.worker_service import WorkerService
    db = next(get_db())
    worker = WorkerService.register_worker(db, payload)
    return {
        "success": True,
        "message": "Worker registered successfully",
        "data": {"worker_id": str(worker.id)}
    }

@router.post("/workers/heartbeat")
async def internal_worker_heartbeat(payload: dict):
    """POST /internal/workers/heartbeat"""
    from app.db.session import get_db
    from app.services.worker_service import WorkerService
    db = next(get_db())
    result = WorkerService.heartbeat(db, payload)
    return {"success": True, "message": "Worker heartbeat updated"}