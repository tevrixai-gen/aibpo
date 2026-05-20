import uuid
from sqlalchemy import Column, String, ForeignKey, Integer, Boolean
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base


class KnowledgeFileVersion(Base):
    __tablename__ = "knowledge_file_versions"


    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    knowledge_file_id = Column(UUID(as_uuid=True), ForeignKey("knowledge_files.id"), nullable=False)
    version_number = Column(Integer, nullable=False)
    s3_file_url = Column(String(500), nullable=False)
    checksum = Column(String(255), nullable=False)

    uploaded_by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    change_summary = Column(String(500), nullable=True)

    is_active = Column(Boolean, default=True)
