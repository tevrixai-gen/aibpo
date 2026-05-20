import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.base import Base

class AIInteractionLog(Base):
    __tablename__ = "ai_interaction_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), index=True)
    
    input_text = Column(Text, nullable=False)
    response_text = Column(Text, nullable=False)
    context_text = Column(Text, nullable=True)
    
    model = Column(String(100), nullable=False)
    version_id = Column(String(50), nullable=True)
    prompt_tokens = Column(Integer, default=0)
    completion_tokens = Column(Integer, default=0)
    latency_ms = Column(Integer, default=0)
    
    metadata_json = Column(JSONB, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class AIEvaluation(Base):
    __tablename__ = "ai_evaluations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    log_id = Column(UUID(as_uuid=True), ForeignKey("ai_interaction_logs.id", ondelete="CASCADE"), index=True)
    
    score = Column(Float, nullable=False) # 0.0 to 1.0
    reason = Column(Text, nullable=True)
    evaluator_model = Column(String(100), nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)

class UserFeedback(Base):
    __tablename__ = "user_feedback"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), index=True)
    log_id = Column(UUID(as_uuid=True), ForeignKey("ai_interaction_logs.id", ondelete="CASCADE"), index=True)
    
    rating = Column(Integer, nullable=False) # 1-5 or binary
    comment = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)

class ImplicitFeedback(Base):
    __tablename__ = "implicit_feedback"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), index=True)
    log_id = Column(UUID(as_uuid=True), ForeignKey("ai_interaction_logs.id", ondelete="CASCADE"), index=True)
    
    signal = Column(String(100), nullable=False) # e.g., "follow_up", "hangup", "interruption"
    value = Column(Float, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)

class BadCase(Base):
    __tablename__ = "bad_cases"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    input_text = Column(Text, nullable=False)
    response_text = Column(Text, nullable=False)
    reason = Column(Text, nullable=True)
    tenant_id = Column(UUID(as_uuid=True), index=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)

class AIVersion(Base):
    __tablename__ = "ai_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    version_name = Column(String(100), unique=True, nullable=False)
    system_prompt = Column(Text, nullable=False)
    model = Column(String(100), nullable=False)
    is_stable = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)

class EvalDataset(Base):
    __tablename__ = "eval_datasets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    input_text = Column(Text, nullable=False)
    expected_output = Column(Text, nullable=True)
    category = Column(String(100), index=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
