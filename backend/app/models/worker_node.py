# app/models/worker_node.py
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base

class WorkerNode(Base):
    __tablename__ = "worker_nodes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    worker_name = Column(String(100), nullable=False)
    worker_type = Column(String(100), nullable=False)
    queue_name = Column(String(100), nullable=False)
    health_status = Column(String(50), default="healthy")
    host = Column(String(255))
    port = Column(Integer)
    cpu_usage = Column(Float, default=0)
    memory_usage = Column(Float, default=0)
    concurrent_jobs = Column(Integer, default=0)
    max_jobs = Column(Integer, default=50)
    last_heartbeat_at = Column(DateTime, default=datetime.utcnow)
