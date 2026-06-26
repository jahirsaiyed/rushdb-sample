"""Identify seasonal patterns in customer behavior."""

import structlog
from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    month = event.timestamp.month
    memory.upsert_record("PATTERN_DETECTION", {
        "trend": f"seasonal_month_{month}_{event.issue_type or 'general'}",
        "frequency": 1,
        "flagged": False,
    }, merge_by=["trend"])
