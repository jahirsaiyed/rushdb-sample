"""Refine per-customer language and vocabulary preferences."""

import structlog
from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    # Covered by preference_extractor in Tier 1; this adds deeper vocabulary mapping
    pass
