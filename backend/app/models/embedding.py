import uuid
from sqlalchemy import Column, String, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base

try:
    from pgvector.sqlalchemy import Vector
    VECTOR_AVAILABLE = True
except ImportError:
    VECTOR_AVAILABLE = False
    Vector = None


class Embedding(Base):
    __tablename__ = "embeddings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False, index=True)
    knowledge_chunk_id = Column(UUID(as_uuid=True), ForeignKey("knowledge_chunks.id"), nullable=False)

    namespace = Column(String(255), nullable=False, index=True)
    embedding_model = Column(String(100), nullable=False)

    if VECTOR_AVAILABLE and Vector is not None:
        vector = Column(Vector(1536), nullable=True)
    else:
        from sqlalchemy import Text
        vector = Column(Text, nullable=True)  # Fallback if pgvector unavailable
