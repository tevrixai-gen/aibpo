
# app/db/partition_manager.py

from sqlalchemy import text
from sqlalchemy.orm import Session


class PartitionManager:
    def __init__(self, db: Session):
        self.db = db

    def create_calls_partition(self, partition_name: str, start_date: str, end_date: str):
        query = f"""
        CREATE TABLE IF NOT EXISTS {partition_name}
        PARTITION OF calls
        FOR VALUES FROM ('{start_date}') TO ('{end_date}');
        """
        self.db.execute(text(query))
        self.db.commit()

    def create_call_logs_partition(self, partition_name: str, start_date: str, end_date: str):
        query = f"""
        CREATE TABLE IF NOT EXISTS {partition_name}
        PARTITION OF call_logs
        FOR VALUES FROM ('{start_date}') TO ('{end_date}');
        """
        self.db.execute(text(query))
        self.db.commit()