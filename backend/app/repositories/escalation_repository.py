# app/repositories/escalation_repository.py

from sqlalchemy.orm import Session
from app.models.escalation_rule import EscalationRule
from app.models.escalation_queue import EscalationQueue
from app.models.human_agent import HumanAgent
from app.models.transfer_log import TransferLog

class EscalationRepository:

    @staticmethod
    def create_rule(db: Session, payload: dict):
        rule = EscalationRule(**payload)
        db.add(rule)
        db.commit()
        db.refresh(rule)
        return rule

    @staticmethod
    def get_all_rules(db: Session):
        return db.query(EscalationRule).filter(EscalationRule.is_active == True).order_by(EscalationRule.priority.asc()).all()

    @staticmethod
    def find_matching_rule(db: Session, company_id: str, trigger_type: str, trigger_value: str):
        return (
            db.query(EscalationRule)
            .filter(
                EscalationRule.company_id == company_id,
                EscalationRule.trigger_type == trigger_type,
                EscalationRule.is_active == True
            )
            .order_by(EscalationRule.priority.asc())
            .first()
        )

    @staticmethod
    def get_all_queues(db: Session):
        return db.query(EscalationQueue).filter(EscalationQueue.is_active == True).order_by(EscalationQueue.priority.asc()).all()

    @staticmethod
    def create_queue(db: Session, payload: dict):
        queue = EscalationQueue(**payload)
        db.add(queue)
        db.commit()
        db.refresh(queue)
        return queue

    @staticmethod
    def get_available_agent(db: Session, company_id: str):
        return (
            db.query(HumanAgent)
            .filter(
                HumanAgent.company_id == company_id,
                HumanAgent.status == "available"
            )
            .order_by(HumanAgent.max_concurrent_calls.asc())
            .first()
        )

    @staticmethod
    def create_transfer_log(db: Session, payload: dict):
        log = TransferLog(**payload)
        db.add(log)
        db.commit()
        db.refresh(log)
        return log