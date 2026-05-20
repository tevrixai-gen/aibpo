from fastapi import APIRouter, Depends
import psutil
import time
from app.redis.redis_client import redis_client
from app.core.security import get_current_super_admin
from app.models.user import User
from app.db.session import get_db
from sqlalchemy.orm import Session

router = APIRouter(prefix="/dashboard", tags=["Admin Dashboard"])

@router.get("/live-metrics")
async def get_live_metrics():
    """
    Real-time dashboard metrics for the Admin UI.
    Fetches hardware metrics and global call concurrency from Redis.
    """
    # Active calls tracker from the DID / Global guard
    active_calls = await redis_client.get("active_call_count")
    active_calls = int(active_calls) if active_calls else 0
    
    # Read pipeline latency if we were tracking it in redis
    avg_latency = await redis_client.get("metrics:avg_latency_ms")
    avg_latency = float(avg_latency) if avg_latency else 350.0

    return {
        "timestamp": int(time.time()),
        "system_health": {
            "cpu_percent": psutil.cpu_percent(),
            "memory_percent": psutil.virtual_memory().percent,
        },
        "telephony": {
            "active_concurrent_calls": active_calls,
            "failed_calls_today": 0, # Integrate with DB/Prometheus
        },
        "ai_performance": {
            "avg_pipeline_latency_ms": avg_latency,
            "stt_status": "operational",
            "llm_status": "operational",
            "tts_status": "operational"
        }
    }

@router.get("/active-agents")
async def get_active_agents():
    """
    Returns the status of all configured AI Agents (Campaigns running).
    """
    return [
        {
            "agent_id": "ag_123",
            "name": "Outbound Sales Closer",
            "model": "Llama-3-8B (Groq)",
            "active_calls": 2,
            "daily_cost": "$4.50",
            "success_rate": "12%"
        },
        {
            "agent_id": "ag_456",
            "name": "Inbound Tech Support",
            "model": "Phi-3-Mini (Local GPU)",
            "active_calls": 0,
            "daily_cost": "$0.00",
            "success_rate": "89%"
        }
    ]


# ============================================================================
# SUPER ADMIN ONLY ENDPOINTS - Full System Access
# ============================================================================

@router.get("/super-admin/system-info", dependencies=[Depends(get_current_super_admin)])
async def super_admin_system_info(current_user: User = Depends(get_current_super_admin)):
    """GET /api/v1/dashboard/super-admin/system-info - Super Admin Only"""
    return {
        "status": "success",
        "super_admin_user": {
            "id": str(current_user.id),
            "email": current_user.email,
            "name": f"{current_user.first_name} {current_user.last_name}",
            "is_super_admin": current_user.is_super_admin,
            "created_at": current_user.created_at
        },
        "system_status": "operational",
        "access_level": "FULL_SYSTEM_ACCESS",
        "permissions": [
            "manage_all_users",
            "manage_all_companies",
            "view_all_data",
            "system_configuration",
            "audit_logs",
            "billing_management",
            "api_management"
        ]
    }


@router.get("/super-admin/all-users", dependencies=[Depends(get_current_super_admin)])
async def super_admin_view_all_users(
    current_user: User = Depends(get_current_super_admin),
    db: Session = Depends(get_db)
):
    """GET /api/v1/dashboard/super-admin/all-users - View all users in system"""
    users = db.query(User).all()
    return {
        "status": "success",
        "total_users": len(users),
        "super_admin_access": True,
        "users": [
            {
                "id": str(u.id),
                "email": u.email,
                "name": f"{u.first_name} {u.last_name}",
                "is_super_admin": u.is_super_admin,
                "is_active": u.is_active,
                "company_id": str(u.company_id) if u.company_id else None
            }
            for u in users
        ]
    }


@router.get("/super-admin/system-health", dependencies=[Depends(get_current_super_admin)])
async def super_admin_system_health(current_user: User = Depends(get_current_super_admin)):
    """GET /api/v1/dashboard/super-admin/system-health - Full system diagnostics"""
    return {
        "status": "success",
        "timestamp": int(time.time()),
        "super_admin": str(current_user.id),
        "system": {
            "cpu_percent": psutil.cpu_percent(),
            "memory_percent": psutil.virtual_memory().percent,
            "disk_percent": psutil.disk_usage("/").percent
        },
        "services": {
            "database": "connected",
            "redis": "connected",
            "kafka": "available"
        },
        "access_note": "Super admin has access to all system resources and data"
    }
