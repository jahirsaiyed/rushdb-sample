"""Predict return probability for customer+product combinations."""

import structlog
from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    returns = memory.find_records("RETURN_RECORD", where={"customer_id": event.customer_id}, limit=50)
    if not returns:
        return
    # Simple heuristic: return risk = returns / total interactions
    resolutions = memory.find_records("RESOLUTION", where={"customer_id": event.customer_id}, limit=50)
    risk = len(returns) / max(len(resolutions), 1)
    logger.info("return_risk_calculated", customer_id=event.customer_id, risk=round(risk, 2))
