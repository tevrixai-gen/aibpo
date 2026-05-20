import uuid
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.db.base import Base

class CallQueue(Base):
    __tablename__ = "call_queues"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    domain_id = Column(String(50), ForeignKey("domains.id"), nullable=True, index=True)
    
    queue_name = Column(String(255), nullable=False, unique=True)
    language_code = Column(String(10), nullable=True)
    priority = Column(Integer, default=1)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class WorkerAssignment(Base):
    __tablename__ = "worker_assignments"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    worker_id = Column(UUID(as_uuid=True), ForeignKey("worker_nodes.id"), nullable=False, index=True)
    queue_id = Column(UUID(as_uuid=True), ForeignKey("call_queues.id"), nullable=False, index=True)
    
    assigned_at = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, default=True)
