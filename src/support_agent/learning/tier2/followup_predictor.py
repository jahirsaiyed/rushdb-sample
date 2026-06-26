"""Predict likely follow-up issues after resolution."""

import structlog

from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    if not event.resolved or not event.issue_type:
        return

    similar = memory.find_records("RESOLUTION", where={"issue_type": event.issue_type}, limit=10)
    followups = [r for r in similar if r.get("followup_needed", False)]

    if len(followups) >= 2:
        logger.info(
            "followup_predicted",
            customer_id=event.customer_id,
            issue_type=event.issue_type,
            likelihood=len(followups) / max(len(similar), 1),
        )
