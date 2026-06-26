"""Find reusable resolution patterns across similar issues."""

import structlog
from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    if not event.issue_type:
        return

    similar = memory.find_records("RESOLUTION", where={"issue_type": event.issue_type, "effective": True}, limit=20)
    if len(similar) < 3:
        return

    # Find the most common effective action
    action_counts: dict[str, int] = {}
    for r in similar:
        action = r.get("action", "")
        if action:
            action_counts[action] = action_counts.get(action, 0) + 1

    if not action_counts:
        return

    best_action = max(action_counts, key=action_counts.get)
    best_count = action_counts[best_action]

    if best_count >= 3:
        memory.upsert_record("PATTERN_DETECTION", {
            "trend": f"effective_resolution_{event.issue_type}",
            "frequency": best_count,
            "affected_products": [],
            "flagged": False,
            "recommended_action": best_action,
        }, merge_by=["trend"])
        logger.info("resolution_pattern_mined", issue_type=event.issue_type, action=best_action, count=best_count)
