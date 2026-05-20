from sqlalchemy.orm import Session
from app.models.human_agent import HumanAgent
import logging

logger = logging.getLogger(__name__)

class HumanAgentRouter:
    @staticmethod
    def get_available_agents(db: Session):
        # Simulated DB call:
        # return db.query(HumanAgent).filter(HumanAgent.status == "available").all()
        class MockAgent:
            def __init__(self, name, load):
                self.name = name
                self.load = load

        return [
            MockAgent("Agent 1", 5),
            MockAgent("Agent 2", 2),
            MockAgent("Agent 3", 8)
        ]

    @staticmethod
    def assign_agent(db: Session, call_id: str):
        agents = HumanAgentRouter.get_available_agents(db)
        if not agents:
            raise Exception("No agents available")
            
        best_agent = sorted(agents, key=lambda a: a.load)[0]
        logger.info(f"Assigned call {call_id} to {best_agent.name} (Load: {best_agent.load})")
        return best_agent
