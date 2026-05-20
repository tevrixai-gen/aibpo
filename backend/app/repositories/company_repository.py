# app/repositories/worker_repository.py

from sqlalchemy.orm import Session
from app.models.worker_node import WorkerNode

class WorkerRepository:

    @staticmethod
    def get_available_worker(db: Session, worker_type: str):
        return (
            db.query(WorkerNode)
            .filter(
                WorkerNode.worker_type == worker_type,
                WorkerNode.health_status == "healthy",
                WorkerNode.concurrent_jobs < WorkerNode.max_jobs
            )
            .order_by(
                WorkerNode.concurrent_jobs.asc(),
                WorkerNode.cpu_usage.asc()
            )
            .first()
        )

    @staticmethod
    def increment_worker_jobs(db: Session, worker_id: str):
        worker = db.query(WorkerNode).filter(
            WorkerNode.id == worker_id
        ).first()

        if worker:
            worker.concurrent_jobs += 1
            db.commit()

        return worker

    @staticmethod
    def decrement_worker_jobs(db: Session, worker_id: str):
        worker = db.query(WorkerNode).filter(
            WorkerNode.id == worker_id
        ).first()

        if worker and worker.concurrent_jobs > 0:
            worker.concurrent_jobs -= 1
            db.commit()

        return worker