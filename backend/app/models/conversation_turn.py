import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.db.base import Base


class ConversationTurn(Base):
    __tablename__ = "conversation_turns"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("conversation_sessions.id"), nullable=False, index=True)
    speaker = Column(String(50), nullable=False)
    message_text = Column(Text, nullable=True)
    token_count = Column(Integer, nullable=True)
    sentiment = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
