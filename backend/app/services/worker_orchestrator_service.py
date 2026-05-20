# app/services/worker_orchestrator_service.py

from app.repositories.worker_repository import WorkerRepository
from app.services.cache_service import CacheService
from app.services.call_flow_service import CallFlowService
from app.services.escalation_service import EscalationService
from app.queue.kafka_producer import KafkaProducerService

class WorkerOrchestratorService:
    producer = KafkaProducerService()

    @staticmethod
    def dispatch(task: dict):
        WorkerOrchestratorService.producer.send("call_tasks", task)


    @staticmethod
    async def process_turn(
        db,
        call_id: str,
        company_id: str,
        transcript: str
    ):
        state = await CacheService.get_call_state(call_id)

        sentiment_worker = WorkerRepository.get_available_worker(db, "sentiment")
        compliance_worker = WorkerRepository.get_available_worker(db, "compliance")
        llm_worker = WorkerRepository.get_available_worker(db, "llm")
        tts_worker = WorkerRepository.get_available_worker(db, "tts")

        sentiment_result = {
            "sentiment": "neutral",
            "score": 0.85
        }

        compliance_result = {
            "risk_detected": False,
            "risk_type": None
        }

        llm_result = {
            "text": "Thank you. Let me explain the available plans.",
            "intent": "product_explanation",
            "confidence": 0.91
        }

        tts_result = {
            "audio_url": "https://cdn.company.com/audio/generated.mp3"
        }

        escalation_needed = False

        if sentiment_result["sentiment"] == "angry":
            escalation_needed = True

        if llm_result["confidence"] < 0.50:
            escalation_needed = True

        if compliance_result["risk_detected"]:
            escalation_needed = True

        if escalation_needed:
            escalation_response = EscalationService.trigger_escalation(
                db=db,
                payload={
                    "call_id": call_id,
                    "company_id": company_id,
                    "trigger_type": "ai_confidence",
                    "trigger_value": "low_confidence"
                }
            )
        else:
            escalation_response = None

        await CacheService.update_call_state(call_id, {
            "last_transcript": transcript,
            "last_response": llm_result["text"],
            "last_intent": llm_result["intent"],
            "sentiment": sentiment_result["sentiment"],
            "confidence_score": llm_result["confidence"],
            "escalation_required": escalation_needed
        })

        return {
            "call_id": call_id,
            "response_text": llm_result["text"],
            "audio_url": tts_result["audio_url"],
            "intent": llm_result["intent"],
            "confidence": llm_result["confidence"],
            "sentiment": sentiment_result["sentiment"],
            "escalation": escalation_response
        }