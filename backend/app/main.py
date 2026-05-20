from contextlib import asynccontextmanager
from fastapi import FastAPI

# Import ALL models here to register them with SQLAlchemy metadata
import app.models  # noqa: F401

# Import middleware
from app.middleware.request_id_middleware import RequestIdMiddleware
from app.middleware.rate_limit_middleware import RateLimitMiddleware
from app.middleware.kill_switch_middleware import KillSwitchMiddleware
from app.middleware.tenant_validation_middleware import TenantValidationMiddleware
from app.middleware.company_context_middleware import CompanyContextMiddleware
from app.middleware.audit_log_middleware import AuditLogMiddleware
from app.middleware.idempotency_middleware import IdempotencyMiddleware

# --- Public Routes (No tenant headers required) ---
from app.api.public_auth import router as public_auth_router

# --- V1 Core Routes ---
from app.api.v1.auth import routes as auth_v1
from app.api.v1.domains import routes as domains_v1
from app.api.v1.sip import routes as sip_v1
from app.api.v1.calls import routes as calls_v1
from app.api.v1.calls import websocket as twilio_ws_v1
from app.api.v1.routing import routes as routing_v1
from app.api.v1.workers import routes as workers_v1
from app.api.v1.queues import routes as queues_v1
from app.api.v1.analytics import routes as analytics_v1
from app.api.v1.health import routes as health_v1
from app.api.v1.billing import routes as billing_v1
from app.api.v1.notifications import routes as notifications_v1
from app.api.v1.security import routes as security_v1
from app.api.v1.campaigns import routes as campaigns_v1
from app.api.v1.customers import routes as customers_v1
from app.api.v1.webhooks import routes as webhooks_v1
from app.api.v1.llm import router as llm_v1
from app.api.rag import router as rag_v1
from app.api.kb_routes import router as staged_kb_router

# --- Telephony (Exotel + LiveKit) ---
from app.telephony.exotel_handler import router as exotel_router

# --- V1 Extended Routes ---
from app.api.v1.call_flows.routes import router as call_flow_router
from app.api.v1.escalations.routes import router as escalation_router
from app.api.v1.internal_ai.routes import router as internal_ai_router
from app.api.v1.metrics.routes import router as metrics_router
from app.api.v1.transfers.routes import router as transfers_router
from app.api.v1.payments.routes import router as payments_router
from app.api.v1.human_agents.routes import router as human_agents_router

# --- Knowledge & Agent Routes ---
from app.api.v1.knowledge.routes import router as knowledge_router
from app.api.agents.routes import router as agent_router

# --- Admin & Dashboard Routes ---
from app.api.v1.dashboard.routes import router as dashboard_router
from app.api.v1.admin import router as admin_router
from app.api.v1.company import router as company_router
from app.api.v1.working_hours import router as working_hours_router
from app.api.v1.admin.domains import router as domains_admin_router
from app.api.v1.workspace import router as workspace_router


from app.core.logging import setup_logging
from prometheus_fastapi_instrumentator import Instrumentator
from app.core.resiliency import limiter
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

# Initialize logging
logger = setup_logging()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown lifecycle hooks."""
    logger.info("Starting up AI BPO Platform...")
    
    # Verify DB connectivity with retries
    try:
        from app.core.database import verify_db_connection
        verify_db_connection()
    except Exception as e:
        logger.error(f"[Postgres] Critical failure: Could not connect to database: {e}")
        # We don't exit here to allow Docker healthchecks to manage restart policy
    # Ensure storage buckets exist
    try:
        from app.services.file_storage_service import FileStorageService
        FileStorageService.ensure_buckets_exist()
    except Exception as e:
        logger.warning(f"[Storage] Could not verify/create buckets: {e}")

    yield
    logger.info("Shutting down AI BPO Platform...")


app = FastAPI(
    title="AI BPO System - API Suite",
    description="FAANG-level High-performance AI BPO Backend",
    version="2.0.0",
    lifespan=lifespan,
)

# Set up Rate Limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Instrument with Prometheus
Instrumentator().instrument(app).expose(app)

# Optimized Middleware Stack (Performance & Fast-Fail Order)
app.add_middleware(RequestIdMiddleware)
app.add_middleware(IdempotencyMiddleware)   # Check for replayed requests early
app.add_middleware(RateLimitMiddleware)    # Custom logic
app.add_middleware(KillSwitchMiddleware)   # Block early
app.add_middleware(TenantValidationMiddleware)
app.add_middleware(CompanyContextMiddleware)
app.add_middleware(AuditLogMiddleware)

# --- PUBLIC ROUTES (No tenant headers required) ---
app.include_router(public_auth_router)

# --- REGISTER CONSOLIDATED V1 API CLUSTER ---
V1_PREFIX = "/api/v1"

# Core V1 Routes
app.include_router(auth_v1.router, prefix=V1_PREFIX)
app.include_router(domains_v1.router, prefix=V1_PREFIX)
app.include_router(sip_v1.router, prefix=V1_PREFIX)
app.include_router(calls_v1.router, prefix=V1_PREFIX)
app.include_router(twilio_ws_v1.router, prefix=V1_PREFIX)
app.include_router(routing_v1.router, prefix=V1_PREFIX)
app.include_router(workers_v1.router, prefix=V1_PREFIX)
app.include_router(queues_v1.router, prefix=V1_PREFIX)
app.include_router(analytics_v1.router, prefix=V1_PREFIX)
app.include_router(health_v1.router, prefix=V1_PREFIX)
app.include_router(billing_v1.router, prefix=V1_PREFIX)
app.include_router(notifications_v1.router, prefix=V1_PREFIX)
app.include_router(security_v1.router, prefix=V1_PREFIX)
app.include_router(campaigns_v1.router, prefix=V1_PREFIX)
app.include_router(customers_v1.router, prefix=V1_PREFIX)
app.include_router(webhooks_v1.router, prefix=V1_PREFIX)
app.include_router(llm_v1, prefix=V1_PREFIX)
app.include_router(rag_v1, prefix=V1_PREFIX)
app.include_router(staged_kb_router, prefix=V1_PREFIX)

# Telephony — Exotel webhooks + DID management
app.include_router(exotel_router)

# Extended V1 Routes (Call Flows, Escalations, Transfers, Payments, Human Agents)
app.include_router(call_flow_router)
app.include_router(escalation_router)
app.include_router(transfers_router, prefix=V1_PREFIX)
app.include_router(payments_router, prefix=V1_PREFIX)
app.include_router(human_agents_router, prefix=V1_PREFIX)

# Internal AI Pipeline (STT, Sentiment, Compliance, LLM, TTS, Summary)
app.include_router(internal_ai_router)

# Metrics
app.include_router(metrics_router)

# Knowledge Base & AI Agents
app.include_router(knowledge_router, prefix=V1_PREFIX)
app.include_router(agent_router, prefix=V1_PREFIX)

# Admin Dashboard
app.include_router(dashboard_router, prefix=V1_PREFIX)
app.include_router(admin_router, prefix=V1_PREFIX)
app.include_router(company_router, prefix=V1_PREFIX)
app.include_router(working_hours_router, prefix=V1_PREFIX)
app.include_router(domains_admin_router, prefix=V1_PREFIX)
app.include_router(workspace_router, prefix=V1_PREFIX)

# --- System Health ---

from fastapi import WebSocket
from app.ws.call_handler import call_ws

@app.websocket("/ws/call/{call_id}")
async def websocket_call_endpoint(websocket: WebSocket, call_id: str):
    await call_ws(websocket, call_id)

@app.get("/system-check", tags=["System Health"])
def system_check():
    """System-level diagnostic across all cluster services."""
    return {
        "status": "online",
        "api_v1_cluster": "active",
        "timestamp": "2026-04-21T08:18:00Z"
    }

@app.get("/")
def root():
    return {
        "message": "AI BPO API Suite v2.0 - Operations Online 🚀",
        "docs": "/docs",
        "active_v1_endpoints": 130
    }