# app/db/shard_router.py

import hashlib


class ShardRouter:
    def __init__(self, shard_count: int):
        self.shard_count = shard_count

    def get_shard(self, company_id: int) -> int:
        hash_value = int(hashlib.md5(str(company_id).encode()).hexdigest(), 16)
        return hash_value % self.shard_count