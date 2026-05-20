# app/services/ai_service.py

from app.repositories.ai_repository import AiRepository


class AiService:
    def __init__(self, ai_repository: AiRepository):
        self.ai_repository = ai_repository

    def create_agent(self, payload: dict):
        return self.ai_repository.create_agent(payload)

    def create_session(self, payload: dict):
        return self.ai_repository.create_session(payload)

    def create_turn(self, payload: dict):
        return self.ai_repository.create_turn(payload)

    def generate_ai_response(self, user_message: str):
        return {
            "message": f"AI response for: {user_message}"
        }