"""Tests for memory schemas and context building.

These tests cover the schema/context layer without requiring a live RushDB instance.
The MemoryClient is mocked for unit testing.
"""

from unittest.mock import MagicMock, patch

from support_agent.memory.schemas import CustomerMemory, MemoryContext, PreferenceMemory, SentimentMemory
from support_agent.memory.context import build_memory_context
from support_agent.memory.client import MemoryClient


def test_memory_context_defaults():
    ctx = MemoryContext(customer_id="test_001")
    assert ctx.customer.trust_score == 50.0
    assert ctx.preferences.tone == "neutral"
    assert ctx.sentiment.current == 0.5
    assert ctx.recent_issues == []


def test_memory_context_to_prompt_str():
    ctx = MemoryContext(
        customer_id="cust_001",
        customer=CustomerMemory(trust_score=82, lifecycle_stage="loyal", churn_risk="low"),
        preferences=PreferenceMemory(tone="casual", verbosity="concise"),
        sentiment=SentimentMemory(current=0.6, trend="declining", micro_frustrations=7),
        self_corrections=[{"wrong_info": "Ships in 2 days", "correct_info": "Ships in 5 days"}],
    )
    prompt = ctx.to_prompt_str()
    assert "82" in prompt
    assert "casual" in prompt
    assert "declining" in prompt
    assert "Ships in 2 days" in prompt
    assert "Ships in 5 days" in prompt


def test_build_memory_context_no_data():
    """When RushDB has no data for a customer, returns defaults."""
    mock_client = MagicMock(spec=MemoryClient)
    mock_client.find_records.return_value = []
    mock_client.find_related.return_value = []

    ctx = build_memory_context(mock_client, "new_customer")
    assert ctx.customer_id == "new_customer"
    assert ctx.customer.trust_score == 50.0
    assert ctx.recent_issues == []


def test_build_memory_context_with_data():
    """When RushDB has data, context is populated."""
    mock_client = MagicMock(spec=MemoryClient)

    def mock_find(label, where=None, limit=10):
        if label == "CUSTOMER":
            return [{"trust_score": 90, "lifecycle_stage": "vip", "churn_risk": "low"}]
        if label == "PREFERENCE":
            return [{"tone": "formal", "verbosity": "detailed", "channel": "email", "language": "en"}]
        if label == "SENTIMENT":
            return [{"score": 0.8, "trend": "improving", "micro_frustrations": 1}]
        if label == "RESOLUTION":
            return [{"action": "full_refund", "effective": True, "reused_count": 3}]
        if label == "SELF_CORRECTION":
            return [{"wrong_info": "X", "correct_info": "Y"}]
        if label == "PRODUCT_AFFINITY":
            return [{"product_id": "prod_001", "score": 0.9}]
        if label == "EXPECTATION_LOG":
            return [{"promise": "delivery by Friday", "status": "pending"}]
        return []

    mock_client.find_records.side_effect = mock_find
    mock_client.find_related.return_value = [{"type": "late_delivery", "category": "shipping"}]

    ctx = build_memory_context(mock_client, "cust_vip")
    assert ctx.customer.trust_score == 90
    assert ctx.preferences.tone == "formal"
    assert ctx.sentiment.trend == "improving"
    assert len(ctx.recent_issues) == 1
    assert len(ctx.effective_resolutions) == 1


def test_build_memory_context_graceful_on_error():
    """When RushDB fails, returns defaults without crashing."""
    mock_client = MagicMock(spec=MemoryClient)
    mock_client.find_records.side_effect = Exception("Connection refused")
    mock_client.find_related.side_effect = Exception("Connection refused")

    ctx = build_memory_context(mock_client, "cust_offline")
    assert ctx.customer_id == "cust_offline"
    assert ctx.customer.trust_score == 50.0
