"""Background learning worker process."""

import time
import structlog

from support_agent.learning.event import ConversationEvent, MessageRecord
from support_agent.learning.orchestrator import PipelineOrchestrator
from support_agent.learning.queue import EventQueue

logger = structlog.get_logger()


def start_worker(poll_interval: float = 2.0, max_iterations: int = 0) -> None:
    """Start the background learning worker.

    Args:
        poll_interval: Seconds between queue polls
        max_iterations: Stop after N iterations (0 = run forever)
    """
    queue = EventQueue()
    orchestrator = PipelineOrchestrator()
    iteration = 0

    logger.info("learning_worker_started")

    while True:
        if max_iterations and iteration >= max_iterations:
            break
        iteration += 1

        event_data = queue.pop()
        if event_data is None:
            time.sleep(poll_interval)
            continue

        try:
            event = _dict_to_event(event_data)
            logger.info("processing_event", conversation_id=event.conversation_id, customer_id=event.customer_id)

            tier1_results = orchestrator.run_tier1(event)
            logger.info("tier1_complete", results=tier1_results)

            # Tier 2 runs periodically (simplified: every 5th event)
            if iteration % 5 == 0:
                orchestrator.run_tier2(event)

        except Exception as e:
            logger.error("event_processing_failed", error=str(e))


def _dict_to_event(data: dict) -> ConversationEvent:
    messages = [
        MessageRecord(role=m.get("role", ""), content=m.get("content", ""), emotion=m.get("emotion", ""))
        for m in data.get("messages", [])
    ]
    return ConversationEvent(
        conversation_id=data.get("conversation_id", ""),
        customer_id=data.get("customer_id", ""),
        channel=data.get("channel", ""),
        messages=messages,
        issue_type=data.get("issue_type"),
        resolution_action=data.get("resolution_action"),
        resolved=data.get("resolved", False),
        escalated=data.get("escalated", False),
        escalated_to=data.get("escalated_to"),
        duration_seconds=data.get("duration_seconds", 0),
        csat_score=data.get("csat_score"),
        promises_made=data.get("promises_made", []),
        corrections_made=data.get("corrections_made", []),
    )


if __name__ == "__main__":
    start_worker()
