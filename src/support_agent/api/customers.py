"""Customer memory admin endpoints."""

from fastapi import APIRouter, Depends, HTTPException

from support_agent.api.auth import verify_token
from support_agent.api.schemas import MemoryProfileResponse
from support_agent.memory import MemoryClient, build_memory_context

router = APIRouter(prefix="/api/v1/customers", tags=["customers"])


@router.get("/{customer_id}/memory", response_model=MemoryProfileResponse)
def get_customer_memory(customer_id: str, auth: dict = Depends(verify_token)):
    if auth.get("role") != "admin":
        raise HTTPException(403, "Admin access required")
    client = MemoryClient()
    ctx = build_memory_context(client, customer_id)
    return MemoryProfileResponse(
        customer_id=customer_id,
        memory={
            "customer": {"trust_score": ctx.customer.trust_score, "lifecycle_stage": ctx.customer.lifecycle_stage, "churn_risk": ctx.customer.churn_risk},
            "preferences": {"tone": ctx.preferences.tone, "verbosity": ctx.preferences.verbosity, "language": ctx.preferences.language},
            "sentiment": {"current": ctx.sentiment.current, "trend": ctx.sentiment.trend, "micro_frustrations": ctx.sentiment.micro_frustrations},
            "recent_issues_count": len(ctx.recent_issues),
            "self_corrections_count": len(ctx.self_corrections),
        },
    )


@router.delete("/{customer_id}/memory")
def delete_customer_memory(customer_id: str, auth: dict = Depends(verify_token)):
    if auth.get("role") != "admin":
        raise HTTPException(403, "Admin access required")
    client = MemoryClient()
    success = client.delete_customer_data(customer_id)
    if not success:
        raise HTTPException(500, "Failed to delete customer memory")
    return {"ok": True, "customer_id": customer_id, "action": "memory_erased"}
