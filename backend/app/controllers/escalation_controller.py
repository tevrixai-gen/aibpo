# app/controllers/escalation_controller.py

from fastapi import HTTPException
from app.services.escalation_service import EscalationService

class EscalationController:

    @staticmethod
    def get_rules(db):
        rules = EscalationService.get_all_rules(db)
        return {
            "success": True,
            "data": rules
        }

    @staticmethod
    def create_rule(db, payload):
        rule = EscalationService.create_rule(db, payload.dict())
        return {
            "success": True,
            "message": "Escalation rule created successfully",
            "data": {
                "rule_id": str(rule.id)
            }
        }

    @staticmethod
    def get_queues(db):
        queues = EscalationService.get_all_queues(db)
        return {
            "success": True,
            "data": queues
        }

    @staticmethod
    def create_queue(db, payload):
        queue = EscalationService.create_queue(db, payload)
        return {
            "success": True,
            "message": "Escalation queue created successfully",
            "data": {
                "queue_id": str(queue.id)
            }
        }

    @staticmethod
    def trigger(db, payload):
        result = EscalationService.trigger_escalation(db, payload.dict())

        if not result:
            raise HTTPException(status_code=404, detail="No escalation rule matched")

        return {
            "success": True,
            "message": "Escalation triggered successfully",
            "data": {
                "transfer_log_id": str(result["transfer_log"].id),
                "assigned_agent_id": str(result["agent"].id) if result["agent"] else None,
                "transfer_type": result["rule"].escalation_type,
                "fallback_channel": result["rule"].fallback_channel
            }
        }