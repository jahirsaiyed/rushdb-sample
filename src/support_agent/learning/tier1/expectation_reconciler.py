"""Track promises made and reconcile against outcomes."""

import structlog

from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    if not event.promises_made:
        return

    for promise in event.promises_made:
        record = {
            "customer_id": event.customer_id,
            "conversation_id": event.conversation_id,
            "promise": promise.get("promise", ""),
            "source": promise.get("source", "agent"),
            "deadline": promise.get("deadline", ""),
            "status": "pending",
            "diverged": False,
        }
        memory.create_record("EXPECTATION_LOG", record)
        logger.info("expectation_logged", customer_id=event.customer_id, promise=record["promise"])
