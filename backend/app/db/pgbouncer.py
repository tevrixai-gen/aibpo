# app/db/pgbouncer.py

PGBOUNCER_CONFIG = {
    "pool_mode": "transaction",
    "max_client_conn": 1000,
    "default_pool_size": 100,
    "reserve_pool_size": 20,
    "server_idle_timeout": 60,
    "server_lifetime": 3600
}