"""Pipeline orchestrator — runs learning pipelines by tier."""

import structlog

from support_agent.learning.event import ConversationEvent
from support_agent.learning.tier1 import (
    expectation_reconciler,
    micro_frustration,
    preference_extractor,
    resolution_effectiveness,
    self_correction,
    sentiment_analyzer,
)
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()

TIER1_PIPELINES = [
    ("preference_extractor", preference_extractor.run),
    ("sentiment_analyzer", sentiment_analyzer.run),
    ("resolution_effectiveness", resolution_effectiveness.run),
    ("self_correction", self_correction.run),
    ("micro_frustration", micro_frustration.run),
    ("expectation_reconciler", expectation_reconciler.run),
]


class PipelineOrchestrator:
    def __init__(self, memory: MemoryClient | None = None):
        self.memory = memory or MemoryClient()

    def run_tier1(self, event: ConversationEvent) -> dict[str, bool]:
        """Run all Tier 1 pipelines. Returns success status per pipeline."""
        results = {}
        for name, pipeline_fn in TIER1_PIPELINES:
            try:
                pipeline_fn(event, self.memory)
                results[name] = True
            except Exception as e:
                logger.error("pipeline_failed", pipeline=name, error=str(e), customer_id=event.customer_id)
                results[name] = False
        return results

    def run_tier2(self, event: ConversationEvent) -> dict[str, bool]:
        """Placeholder — Tier 2 pipelines added in Task 12."""
        return {}

    def run_tier3(self, event: ConversationEvent) -> dict[str, bool]:
        """Placeholder — Tier 3 pipelines added in Task 12."""
        return {}
