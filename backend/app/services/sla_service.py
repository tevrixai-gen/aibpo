class SLAService:
    @staticmethod
    def check_sla(latency: float) -> str:
        if latency > 200:
            return "violation"
        return "ok"

    @staticmethod
    def prioritize_call(call) -> str:
        if getattr(call, 'is_vip', False):
            return "priority_tasks"
        return "normal_tasks"
