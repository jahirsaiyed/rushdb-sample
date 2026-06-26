"""Track whether resolutions actually worked."""

import structlog

from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    if not event.resolution_action:
        return

    record = {
        "customer_id": event.customer_id,
        "conversation_id": event.conversation_id,
        "action": event.resolution_action,
        "effective": event.resolved and not event.escalated,
        "reused_count": 0,
        "followup_needed": not event.resolved,
        "issue_type": event.issue_type or "unknown",
    }
    memory.create_record("RESOLUTION", record)
    logger.info("resolution_tracked", customer_id=event.customer_id, effective=record["effective"])
