"""Track unresolved queries to identify agent improvement areas."""

import structlog
from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    if event.resolved:
        return
    memory.create_record("AGENT_SKILL_GAP", {
        "issue_type": event.issue_type or "unknown",
        "escalated": event.escalated,
        "conversation_id": event.conversation_id,
    })
    logger.info("skill_gap_recorded", issue_type=event.issue_type)
