# app/services/queue_priority_service.py

class QueuePriorityService:

    PRIORITY_MAP = {
        "vip_customer": 1,
        "payment_issue": 2,
        "legal_issue": 3,
        "customer_angry": 4,
        "general_support": 5
    }

    @staticmethod
    def calculate_priority(trigger_type: str):
        return QueuePriorityService.PRIORITY_MAP.get(trigger_type, 5)