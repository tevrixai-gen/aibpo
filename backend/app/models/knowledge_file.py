import uuid
from sqlalchemy import Column, String, ForeignKey, BigInteger, Boolean, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import Base


class KnowledgeFile(Base):
    __tablename__ = "knowledge_files"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False, index=True)
    uploaded_by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    file_name = Column(String(255), nullable=False)
    original_file_url = Column(Text, nullable=False)
    file_type = Column(String(100), nullable=False)
    category = Column(String(100), nullable=False)

    file_size = Column(BigInteger, nullable=False)
    checksum = Column(String(255), nullable=True)

    namespace = Column(String(255), nullable=False, index=True)
    upload_status = Column(String(50), default="uploaded")
    processing_status = Column(String(50), default="pending")

    total_chunks = Column(BigInteger, default=0)
    embedding_model = Column(String(100), nullable=True)

    is_active = Column(Boolean, default=True)

    chunks = relationship("KnowledgeChunk", back_populates="knowledge_file")

from sqlalchemy import Index

Index("ix_knowledge_files_company_id", KnowledgeFile.company_id)
Index("ix_knowledge_files_namespace", KnowledgeFile.namespace)
Index("ix_knowledge_files_processing_status", KnowledgeFile.processing_status)
Index("ix_knowledge_files_category", KnowledgeFile.category)
