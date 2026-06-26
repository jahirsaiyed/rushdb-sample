"""Track compounding micro-frustrations."""

import structlog

from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()

FRUSTRATION_THRESHOLD = 7


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    if event.resolved and event.csat_score and event.csat_score >= 4.0:
        return  # Happy resolution, no frustration

    existing = memory.find_records(
        "MICRO_FRUSTRATION",
        where={"customer_id": event.customer_id},
        limit=1,
    )

    current_count = 0
    if existing:
        current_count = existing[0].get("compound_score", 0)

    increment = 0
    if not event.resolved:
        increment = 2
    elif event.escalated:
        increment = 1
    elif event.csat_score and event.csat_score < 3.0:
        increment = 1

    if increment == 0:
        return

    new_score = current_count + increment
    record = {
        "customer_id": event.customer_id,
        "type": event.issue_type or "general",
        "severity": "high" if new_score >= FRUSTRATION_THRESHOLD else "medium",
        "compound_score": new_score,
        "threshold_alert": new_score >= FRUSTRATION_THRESHOLD,
    }
    memory.upsert_record("MICRO_FRUSTRATION", record, merge_by=["customer_id"])
    logger.info("micro_frustration_updated", customer_id=event.customer_id, score=new_score, alert=record["threshold_alert"])
