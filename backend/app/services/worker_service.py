from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from uuid import UUID
import logging
from datetime import datetime

from app.models.worker_node import WorkerNode
from app.redis.redis_client import redis_client

logger = logging.getLogger(__name__)

from app.queue.kafka_consumer import KafkaConsumerService
from app.queue.dlq_service import DLQService

class WorkerService:

    async def start(self):
        consumer = KafkaConsumerService("call_tasks")
        for message in consumer.listen():
            try:
                await self.process(message.value)
                if consumer.consumer:
                    consumer.consumer.commit()
            except Exception as e:
                logger.error(f"Worker task failed: {e}")
                DLQService().push({"error": str(e), "task": message.value})

    async def process(self, task: dict):
        # Implementation of generic task routing to specific worker services
        pass

    @staticmethod
    def create_worker(db: Session, payload: Any) -> WorkerNode:
        worker = WorkerNode(
            worker_name=payload.worker_name,
            worker_type=payload.worker_type,
            queue_name=getattr(payload, 'queue_name', ''),
            host=getattr(payload, 'host', ''),
            port=getattr(payload, 'port', 0),
            max_jobs=getattr(payload, 'max_jobs', 50)
        )
        db.add(worker)
        db.commit()
        db.refresh(worker)
        return worker

    @staticmethod
    def register_worker(db: Session, payload: dict) -> WorkerNode:
        worker = WorkerNode(**payload)
        db.add(worker)
        db.commit()
        db.refresh(worker)
        return worker

    @staticmethod
    def heartbeat(db: Session, payload: dict):
        worker = db.query(WorkerNode).filter(
            WorkerNode.id == payload["worker_id"]
        ).first()

        if not worker:
            return None

        worker.cpu_usage = payload.get("cpu_usage", 0)
        worker.memory_usage = payload.get("memory_usage", 0)
        worker.concurrent_jobs = payload.get("concurrent_jobs", 0)
        worker.health_status = "healthy"
        worker.last_heartbeat_at = datetime.utcnow()
        db.commit()

        # Also update Redis for fast access
        redis_client.set(f"worker:health:{worker.id}", "healthy", ex=60)

        return worker

    @staticmethod
    def get_worker_health(db: Session, worker_id: UUID) -> Dict[str, Any]:
        worker = db.query(WorkerNode).filter(WorkerNode.id == worker_id).first()
        if not worker:
            raise Exception("Worker not found")
        return {
            "status": worker.health_status,
            "cpu_usage": worker.cpu_usage,
            "memory_usage": worker.memory_usage
        }

    @staticmethod
    def get_worker_capacity(db: Session, worker_id: UUID) -> Dict[str, Any]:
        worker = db.query(WorkerNode).filter(WorkerNode.id == worker_id).first()
        if not worker:
            raise Exception("Worker not found")
        return {
            "max_jobs": worker.max_jobs,
            "concurrent_jobs": worker.concurrent_jobs,
            "available_slots": worker.max_jobs - worker.concurrent_jobs
        }

    @staticmethod
    def get_worker_assignments(db: Session, worker_id: UUID) -> List[Dict[str, Any]]:
        # Simplified - return worker info
        worker = db.query(WorkerNode).filter(WorkerNode.id == worker_id).first()
        if not worker:
            return []
        return [{"queue_name": worker.queue_name, "worker_type": worker.worker_type}]

    @staticmethod
    def mark_worker_unhealthy(db: Session, worker_id: str):
        worker = db.query(WorkerNode).filter(
            WorkerNode.id == worker_id
        ).first()

        if not worker:
            return None

        worker.health_status = "unhealthy"
        db.commit()
        db.refresh(worker)

        # Update Redis
        redis_client.set(f"worker:health:{worker.id}", "unhealthy", ex=60)

        return worker

    @staticmethod
    def get_worker_metrics(db: Session):
        workers = db.query(WorkerNode).all()
        return [
            {
                "worker_id": str(w.id),
                "worker_name": w.worker_name,
                "worker_type": w.worker_type,
                "health_status": w.health_status,
                "cpu_usage": w.cpu_usage,
                "memory_usage": w.memory_usage,
                "concurrent_jobs": w.concurrent_jobs
            }
            for w in workers
        ]

    @staticmethod
    def get_worker_failures(db: Session, payload: dict):
        # Placeholder - log failure and return
        from app.models.call_failure import CallFailure
        failure = CallFailure(**payload)
        db.add(failure)
        db.commit()
        db.refresh(failure)
        return failure