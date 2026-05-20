# app/db/retention_manager.py

from sqlalchemy import text
from sqlalchemy.orm import Session


class RetentionManager:
    def __init__(self, db: Session):
        self.db = db

    def delete_old_call_logs(self):
        query = """
        DELETE FROM call_logs
        WHERE created_at < NOW() - INTERVAL '90 days'
        """
        self.db.execute(text(query))
        self.db.commit()

    def delete_old_webhook_logs(self):
        query = """
        DELETE FROM webhook_logs
        WHERE created_at < NOW() - INTERVAL '30 days'
        """
        self.db.execute(text(query))
        self.db.commit()

    def delete_old_audit_logs(self):
        query = """
        DELETE FROM audit_logs
        WHERE created_at < NOW() - INTERVAL '180 days'
        """
        self.db.execute(text(query))
        self.db.commit()