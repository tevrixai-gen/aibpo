import os
from datetime import datetime


class BackupService:

    @staticmethod
    def generate_backup_name(prefix: str):
        timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
        return f"{prefix}_{timestamp}.backup"

    @staticmethod
    def get_backup_path(filename: str):
        return os.path.join("/backups", filename)