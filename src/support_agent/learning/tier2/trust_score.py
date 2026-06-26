"""Recalculate customer trust score from history."""

import structlog
from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    resolutions = memory.find_records("RESOLUTION", where={"customer_id": event.customer_id}, limit=50)
    returns = memory.find_records("RETURN_RECORD", where={"customer_id": event.customer_id}, limit=50)

    total_interactions = len(resolutions)
    if total_interactions == 0:
        return

    effective_count = sum(1 for r in resolutions if r.get("effective", False))
    escalation_count = sum(1 for r in resolutions if not r.get("effective", False))
    return_count = len(returns)

    # Trust formula: base 50 + effective bonus - escalation penalty - return penalty
    trust = 50.0
    trust += (effective_count / total_interactions) * 30  # up to +30
    trust -= (escalation_count / max(total_interactions, 1)) * 20  # up to -20
    trust -= min(return_count * 3, 15)  # -3 per return, max -15
    trust = max(0.0, min(100.0, trust))

    memory.upsert_record("CUSTOMER", {"customer_id": event.customer_id, "trust_score": round(trust, 1)}, merge_by=["customer_id"])
    logger.info("trust_score_updated", customer_id=event.customer_id, trust_score=trust)
