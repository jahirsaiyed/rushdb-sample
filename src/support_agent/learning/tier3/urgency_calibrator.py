"""Calibrate urgency detection based on customer history."""

import structlog
from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    # Track escalation frequency to calibrate urgency
    if event.escalated:
        existing = memory.find_records("URGENCY_PROFILE", where={"customer_id": event.customer_id}, limit=1)
        escalation_count = (existing[0].get("escalation_count", 0) + 1) if existing else 1
        memory.upsert_record("URGENCY_PROFILE", {
            "customer_id": event.customer_id,
            "escalation_count": escalation_count,
            "avg_genuine": escalation_count <= 3,
        }, merge_by=["customer_id"])
