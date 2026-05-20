# app/services/escalation_service.py

from app.repositories.escalation_repository import EscalationRepository

class EscalationService:

    @staticmethod
    def get_all_rules(db):
        rules = EscalationRepository.get_all_rules(db)
        return [
            {
                "rule_id": str(r.id),
                "rule_name": r.rule_name,
                "trigger_type": r.trigger_type,
                "trigger_value": r.trigger_value,
                "escalation_type": r.escalation_type,
                "fallback_channel": r.fallback_channel
            }
            for r in rules
        ]

    @staticmethod
    def create_rule(db, payload: dict):
        return EscalationRepository.create_rule(db, payload)

    @staticmethod
    def get_all_queues(db):
        queues = EscalationRepository.get_all_queues(db)
        return [
            {
                "queue_id": str(q.id),
                "queue_name": q.queue_name,
                "queue_type": q.queue_type,
                "priority": q.priority,
                "routing_strategy": q.routing_strategy
            }
            for q in queues
        ]

    @staticmethod
    def create_queue(db, payload: dict):
        return EscalationRepository.create_queue(db, payload)

    @staticmethod
    def trigger_escalation(db, payload):
        rule = EscalationRepository.find_matching_rule(
            db=db,
            company_id=payload["company_id"],
            trigger_type=payload["trigger_type"],
            trigger_value=payload["trigger_value"]
        )

        if not rule:
            return None

        agent = EscalationRepository.get_available_agent(
            db=db,
            company_id=payload["company_id"]
        )

        transfer_log = EscalationRepository.create_transfer_log(db, {
            "call_id": payload["call_id"],
            "escalation_rule_id": str(rule.id),
            "transfer_type": rule.escalation_type,
            "source_agent_type": "ai",
            "target_agent_id": str(agent.id) if agent else None,
            "transfer_status": "pending",
            "transfer_reason": payload["trigger_value"]
        })

        return {
            "rule": rule,
            "agent": agent,
            "transfer_log": transfer_log
        }