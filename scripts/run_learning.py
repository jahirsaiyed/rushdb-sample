"""Manually trigger learning pipelines for testing."""

from support_agent.learning.event import ConversationEvent, MessageRecord
from support_agent.learning.orchestrator import PipelineOrchestrator


def run():
    orchestrator = PipelineOrchestrator()

    event = ConversationEvent(
        conversation_id="manual_001",
        customer_id="cust_001",
        channel="chat",
        messages=[
            MessageRecord(role="user", content="Where is my order? This is the third time it's late!"),
            MessageRecord(role="assistant", content="I sincerely apologize for the repeated delays. Let me check your order status and offer compensation."),
        ],
        issue_type="late_delivery",
        resolution_action="offered_15_percent_discount",
        resolved=True,
        csat_score=3.0,
    )

    print("Running Tier 1 pipelines...")
    t1 = orchestrator.run_tier1(event)
    print(f"Tier 1 results: {t1}")

    print("Running Tier 2 pipelines...")
    t2 = orchestrator.run_tier2(event)
    print(f"Tier 2 results: {t2}")

    print("Running Tier 3 pipelines...")
    t3 = orchestrator.run_tier3(event)
    print(f"Tier 3 results: {t3}")


if __name__ == "__main__":
    run()
