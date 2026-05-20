# app/core/sharding.py
import hashlib
import logging
from typing import List

logger = logging.getLogger(__name__)

class ShardingManager:
    """
    FAANG: Consistent sharding logic for multi-tenant isolation and scaling.
    Ensures a tenant always lands on the same database shard.
    """
    
    def __init__(self, shard_count: int = 4):
        self.shard_count = shard_count

    def get_shard_id(self, tenant_id: str) -> int:
        """
        Returns a shard ID (0 to shard_count-1) based on tenant_id.
        """
        # Using hash of tenant_id for consistent mapping
        hash_val = int(hashlib.md5(tenant_id.encode()).hexdigest(), 16)
        return hash_val % self.shard_count

    def get_connection_string(self, tenant_id: str, base_url: str) -> str:
        """
        Example: db_host_0, db_host_1, etc.
        """
        shard_id = self.get_shard_id(tenant_id)
        # In a real system, you'd have a map of shard_id to actual hostnames
        return base_url.replace("localhost", f"db-shard-{shard_id}")

sharding_manager = ShardingManager()
