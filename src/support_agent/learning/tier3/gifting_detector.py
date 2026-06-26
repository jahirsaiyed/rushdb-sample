"""Detect gift purchase patterns."""

import structlog
from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    # Gift detection happens primarily at the ecommerce data layer
    # This pipeline looks for conversational signals about gifts
    for msg in event.messages:
        if any(word in msg.content.lower() for word in ["gift", "present", "surprise", "birthday", "anniversary"]):
            memory.upsert_record("PREFERENCE", {
                "customer_id": event.customer_id,
                "has_gift_history": True,
            }, merge_by=["customer_id"])
            logger.info("gift_pattern_detected", customer_id=event.customer_id)
            return
