"""Link conversations across channels."""

import structlog
from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    memory.upsert_record("PREFERENCE", {
        "customer_id": event.customer_id,
        "last_channel": event.channel,
    }, merge_by=["customer_id"])
