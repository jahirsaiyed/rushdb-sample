"""Detect customer lifecycle stage transitions."""

import structlog
from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    resolutions = memory.find_records("RESOLUTION", where={"customer_id": event.customer_id}, limit=100)
    frustrations = memory.find_records("MICRO_FRUSTRATION", where={"customer_id": event.customer_id}, limit=1)

    interaction_count = len(resolutions)
    frustration_score = frustrations[0].get("compound_score", 0) if frustrations else 0

    if interaction_count <= 2:
        stage = "new"
    elif interaction_count <= 10 and frustration_score < 5:
        stage = "active"
    elif interaction_count > 10 and frustration_score < 3:
        stage = "loyal"
    elif frustration_score >= 7:
        stage = "at_risk"
    else:
        stage = "active"

    churn_risk = "high" if frustration_score >= 7 else "medium" if frustration_score >= 4 else "low"

    memory.upsert_record("LIFECYCLE_MOMENTUM", {
        "customer_id": event.customer_id,
        "stage": stage,
        "velocity": "declining" if frustration_score >= 5 else "stable",
        "churn_risk": churn_risk,
    }, merge_by=["customer_id"])

    memory.upsert_record("CUSTOMER", {
        "customer_id": event.customer_id,
        "lifecycle_stage": stage,
        "churn_risk": churn_risk,
    }, merge_by=["customer_id"])

    logger.info("lifecycle_updated", customer_id=event.customer_id, stage=stage, churn_risk=churn_risk)
