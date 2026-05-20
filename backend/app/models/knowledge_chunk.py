import uuid
from sqlalchemy import Column, String, ForeignKey, Integer, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import Base


class KnowledgeChunk(Base):
    __tablename__ = "knowledge_chunks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False, index=True)
    knowledge_file_id = Column(UUID(as_uuid=True), ForeignKey("knowledge_files.id"), nullable=False)

    chunk_index = Column(Integer, nullable=False)
    chunk_text = Column(Text, nullable=False)
    token_count = Column(Integer, default=0)

    namespace = Column(String(255), nullable=False, index=True)
    embedding_status = Column(String(50), default="pending")

    knowledge_file = relationship("KnowledgeFile", back_populates="chunks")

from sqlalchemy import Index

Index("ix_knowledge_chunks_company_id", KnowledgeChunk.company_id)
Index("ix_knowledge_chunks_namespace", KnowledgeChunk.namespace)
Index("ix_knowledge_chunks_knowledge_file_id", KnowledgeChunk.knowledge_file_id)
