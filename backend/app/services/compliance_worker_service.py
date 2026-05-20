from app.workers.compliance_worker import ComplianceWorker

class ComplianceWorkerService:

    @staticmethod
    async def check_compliance(transcript, rules):
        return await ComplianceWorker.process(transcript, rules)
