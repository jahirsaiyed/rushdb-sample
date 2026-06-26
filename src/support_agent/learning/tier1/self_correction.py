"""Log self-corrections when the agent was corrected during conversation."""

import structlog

from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    if not event.corrections_made:
        return

    for correction in event.corrections_made:
        record = {
            "customer_id": event.customer_id,
            "conversation_id": event.conversation_id,
            "wrong_info": correction.get("wrong", ""),
            "correct_info": correction.get("right", ""),
            "source": correction.get("source", "customer_correction"),
            "applies_to": correction.get("topic", "general"),
        }
        memory.create_record("SELF_CORRECTION", record)
        logger.info("self_correction_logged", customer_id=event.customer_id, topic=record["applies_to"])
