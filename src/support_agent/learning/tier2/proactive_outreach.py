"""Evaluate whether proactive outreach should be triggered."""

import structlog
from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    frustrations = memory.find_records("MICRO_FRUSTRATION", where={"customer_id": event.customer_id}, limit=1)
    if not frustrations:
        return

    score = frustrations[0].get("compound_score", 0)
    if score >= 5:
        logger.info("proactive_outreach_triggered", customer_id=event.customer_id, frustration_score=score)
        # In production: push to notification queue
