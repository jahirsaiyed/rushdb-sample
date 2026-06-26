"""Build a full MemoryContext for a customer from RushDB."""

import structlog

from support_agent.memory.client import MemoryClient
from support_agent.memory.queries import (
    get_active_expectations,
    get_customer_preferences,
    get_customer_record,
    get_effective_resolutions,
    get_latest_sentiment,
    get_product_affinities,
    get_recent_issues,
    get_self_corrections,
)
from support_agent.memory.schemas import (
    CustomerMemory,
    MemoryContext,
    PreferenceMemory,
    SentimentMemory,
)

logger = structlog.get_logger()


def build_memory_context(client: MemoryClient, customer_id: str) -> MemoryContext:
    """Load full customer memory context from RushDB.

    Gracefully degrades: if RushDB is unavailable or data is missing,
    returns a default MemoryContext so conversations can proceed.
    """
    ctx = MemoryContext(customer_id=customer_id)

    try:
        cust = get_customer_record(client, customer_id)
        if cust:
            ctx.customer = CustomerMemory(
                trust_score=cust.get("trust_score", 50.0),
                lifecycle_stage=cust.get("lifecycle_stage", "new"),
                churn_risk=cust.get("churn_risk", "unknown"),
            )

        prefs = get_customer_preferences(client, customer_id)
        if prefs:
            ctx.preferences = PreferenceMemory(
                tone=prefs.get("tone", "neutral"),
                verbosity=prefs.get("verbosity", "normal"),
                channel=prefs.get("channel", "chat"),
                contact_time=prefs.get("contact_time", ""),
                language=prefs.get("language", "en"),
            )

        sentiment = get_latest_sentiment(client, customer_id)
        if sentiment:
            ctx.sentiment = SentimentMemory(
                current=sentiment.get("score", 0.5),
                trend=sentiment.get("trend", "stable"),
                micro_frustrations=sentiment.get("micro_frustrations", 0),
            )

        ctx.recent_issues = get_recent_issues(client, customer_id)
        ctx.effective_resolutions = get_effective_resolutions(client, customer_id)
        ctx.self_corrections = get_self_corrections(client, customer_id)
        ctx.product_affinities = get_product_affinities(client, customer_id)
        ctx.active_expectations = get_active_expectations(client, customer_id)

    except Exception as e:
        logger.warning("memory_context_load_degraded", customer_id=customer_id, error=str(e))

    return ctx
