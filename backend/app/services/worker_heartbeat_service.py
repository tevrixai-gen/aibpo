# app/services/worker_heartbeat_service.py

class WorkerHeartbeatService:

    @staticmethod
    def update_heartbeat(db, worker_id: str, payload: dict):
        worker = db.query(WorkerNode).filter(
            WorkerNode.id == worker_id
        ).first()

        if not worker:
            return None

        worker.cpu_usage = payload["cpu_usage"]
        worker.memory_usage = payload["memory_usage"]
        worker.concurrent_jobs = payload["concurrent_jobs"]
        worker.last_heartbeat_at = datetime.utcnow()

        db.commit()
        db.refresh(worker)

        return worker