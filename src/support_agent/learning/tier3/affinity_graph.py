"""Build product affinity scores from interaction patterns."""

import structlog
from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    # Extract product mentions from conversation
    product_mentions = set()
    for msg in event.messages:
        content_lower = msg.content.lower()
        if any(word in content_lower for word in ["product", "item", "order"]):
            product_mentions.add(event.issue_type or "general")

    for product_context in product_mentions:
        existing = memory.find_records("PRODUCT_AFFINITY", where={"customer_id": event.customer_id, "context": product_context}, limit=1)
        current_score = existing[0].get("score", 0) if existing else 0
        memory.upsert_record("PRODUCT_AFFINITY", {
            "customer_id": event.customer_id,
            "context": product_context,
            "score": min(current_score + 0.1, 1.0),
            "browse_count": (existing[0].get("browse_count", 0) + 1) if existing else 1,
        }, merge_by=["customer_id", "context"])
