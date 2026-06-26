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
from support_agent.learning.tier2 import (
    trust_score,
    lifecycle_detector,
    resolution_miner,
    proactive_outreach,
    followup_predictor,
)
from support_agent.learning.tier3 import (
    cross_customer_patterns,
    product_knowledge,
    affinity_graph,
    return_risk,
    social_graph,
    escalation_profiler,
    seasonal_patterns,
    agent_skill_gaps,
    language_adaptation,
    gifting_detector,
    channel_continuity,
    urgency_calibrator,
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

TIER2_PIPELINES = [
    ("trust_score", trust_score.run),
    ("lifecycle_detector", lifecycle_detector.run),
    ("resolution_miner", resolution_miner.run),
    ("proactive_outreach", proactive_outreach.run),
    ("followup_predictor", followup_predictor.run),
]

TIER3_PIPELINES = [
    ("cross_customer_patterns", cross_customer_patterns.run),
    ("product_knowledge", product_knowledge.run),
    ("affinity_graph", affinity_graph.run),
    ("return_risk", return_risk.run),
    ("social_graph", social_graph.run),
    ("escalation_profiler", escalation_profiler.run),
    ("seasonal_patterns", seasonal_patterns.run),
    ("agent_skill_gaps", agent_skill_gaps.run),
    ("language_adaptation", language_adaptation.run),
    ("gifting_detector", gifting_detector.run),
    ("channel_continuity", channel_continuity.run),
    ("urgency_calibrator", urgency_calibrator.run),
]


class PipelineOrchestrator:
    def __init__(self, memory: MemoryClient | None = None):
        self.memory = memory or MemoryClient()

    def _run_pipelines(self, pipelines: list, event: ConversationEvent) -> dict[str, bool]:
        results = {}
        for name, pipeline_fn in pipelines:
            try:
                pipeline_fn(event, self.memory)
                results[name] = True
            except Exception as e:
                logger.error("pipeline_failed", pipeline=name, error=str(e), customer_id=event.customer_id)
                results[name] = False
        return results

    def run_tier1(self, event: ConversationEvent) -> dict[str, bool]:
        """Run all Tier 1 pipelines. Returns success status per pipeline."""
        return self._run_pipelines(TIER1_PIPELINES, event)

    def run_tier2(self, event: ConversationEvent) -> dict[str, bool]:
        """Run all Tier 2 pipelines (hourly aggregation). Returns success status per pipeline."""
        return self._run_pipelines(TIER2_PIPELINES, event)

    def run_tier3(self, event: ConversationEvent) -> dict[str, bool]:
        """Run all Tier 3 pipelines (daily deep analysis). Returns success status per pipeline."""
        return self._run_pipelines(TIER3_PIPELINES, event)
