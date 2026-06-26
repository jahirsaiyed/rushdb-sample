"""Detect patterns emerging across multiple customers."""

import structlog
from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    if not event.issue_type:
        return

    recent_issues = memory.find_records("ISSUE", where={"type": event.issue_type}, limit=50)
    if len(recent_issues) >= 5:
        memory.upsert_record("PATTERN_DETECTION", {
            "trend": f"cross_customer_{event.issue_type}",
            "frequency": len(recent_issues),
            "affected_products": list({i.get("product_id", "") for i in recent_issues if i.get("product_id")}),
            "flagged": len(recent_issues) >= 10,
        }, merge_by=["trend"])
        logger.info("cross_customer_pattern", issue_type=event.issue_type, count=len(recent_issues))
