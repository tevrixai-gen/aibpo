# app/repositories/ai_repository.py

from sqlalchemy.orm import Session
from app.models.ai_agent import AiAgent
from app.models.conversation_session import ConversationSession
from app.models.conversation_turn import ConversationTurn


class AiRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_agent(self, payload: dict):
        agent = AiAgent(**payload)
        self.db.add(agent)
        self.db.commit()
        self.db.refresh(agent)
        return agent

    def create_session(self, payload: dict):
        session = ConversationSession(**payload)
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session

    def create_turn(self, payload: dict):
        turn = ConversationTurn(**payload)
        self.db.add(turn)
        self.db.commit()
        self.db.refresh(turn)
        return turn