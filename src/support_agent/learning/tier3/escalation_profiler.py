"""Profile human agents' strengths for optimal escalation routing."""

import structlog
from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    if not event.escalated or not event.escalated_to:
        return
    memory.upsert_record("ESCALATION_PROFILE", {
        "human_agent_id": event.escalated_to,
        "category": event.issue_type or "general",
        "resolved": event.resolved,
    }, merge_by=["human_agent_id", "category"])
