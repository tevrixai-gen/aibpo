# services/call_queue_service.py

import time


class CallQueueService:

    @staticmethod
    def add_call_to_queue(
        redis_client,
        company_id,
        call_session_id,
        priority_score
    ):
        key = f"company:{company_id}:call_queue"

        redis_client.zadd(
            key,
            {
                call_session_id: priority_score
            }
        )

    @staticmethod
    def pop_next_call(redis_client, company_id):
        key = f"company:{company_id}:call_queue"

        result = redis_client.zrevrange(key, 0, 0)

        if not result:
            return None

        call_session_id = result[0]
        redis_client.zrem(key, call_session_id)

    @staticmethod
    def get_company_queues(redis_client, company_id) -> dict:
        """Step 49: Get Company Queues Status."""
        q_key = f"company:{company_id}:call_queue"
        r_key = f"company:{company_id}:retry_queue"
        d_key = f"company:{company_id}:dead_letter_queue"
        
        return {
            "call_queue_depth": redis_client.zcard(q_key),
            "retry_queue_depth": redis_client.zcard(r_key) if redis_client.exists(r_key) else 0,
            "dead_letter_queue_depth": redis_client.zcard(d_key) if redis_client.exists(d_key) else 0,
            "average_wait_time_seconds": 18 
        }

# recommended cache aside with local cache + Redis + PostgreSQL

def get_company_profile(
    company_id,
    local_cache,
    redis_client,
    db
):
    local_key = f"company_profile:{company_id}"

    if local_key in local_cache:
        return local_cache[local_key]

    redis_key = f"company:{company_id}:profile"

    cached = redis_client.hgetall(redis_key)

    if cached:
        local_cache[local_key] = cached
        return cached

    company = load_company_from_db(db, company_id)

    redis_client.hset(redis_key, mapping=company)
    redis_client.expire(redis_key, 3600)

    local_cache[local_key] = company

    return company

# recommended TTL jitter to avoid cache stampede

import random


def get_ttl_with_jitter(base_ttl=3600):
    return base_ttl + random.randint(60, 300)

# recommended circuit breaker around Redis failures

class RedisCircuitBreaker:
    failure_count = 0
    max_failures = 5
    is_open = False

    @classmethod
    def execute(cls, func, *args, **kwargs):
        if cls.is_open:
            raise Exception("Redis circuit breaker open")

        try:
            result = func(*args, **kwargs)
            cls.failure_count = 0
            return result
        except Exception:
            cls.failure_count += 1

            if cls.failure_count >= cls.max_failures:
                cls.is_open = True

            raise

# request id tracing example

import uuid


def generate_request_id():
    return str(uuid.uuid4())

# Redis semaphore for concurrent call slot management

class ConcurrentCallSemaphoreService:

    @staticmethod
    def acquire_call_slot(redis_client, company_id, max_calls):
        key = f"company:{company_id}:call_slots"

        current = redis_client.incr(key)

        if current > max_calls:
            redis_client.decr(key)
            return False

        redis_client.expire(key, 7200)
        return True

    @staticmethod
    def release_call_slot(redis_client, company_id):
        key = f"company:{company_id}:call_slots"

        current = redis_client.decr(key)

        if current < 0:
            redis_client.set(key, 0)


# app/services/call_queue_service.py

class CallQueueService:

    @staticmethod
    def enqueue_call(db, payload: dict):
        queue = EscalationQueue(
            company_id=payload["company_id"],
            queue_name=payload["queue_name"],
            queue_type=payload["queue_type"],
            priority=payload["priority"]
        )

        db.add(queue)
        db.commit()
        db.refresh(queue)

        return queue

    @staticmethod
    def get_next_queue(db, company_id: str):
        return (
            db.query(EscalationQueue)
            .filter(
                EscalationQueue.company_id == company_id,
                EscalationQueue.is_active == True
            )
            .order_by(
                EscalationQueue.priority.asc()
            )
            .first()
        )