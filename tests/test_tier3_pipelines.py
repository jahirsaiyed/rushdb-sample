"""Tests for Tier 3 learning pipelines."""

from unittest.mock import MagicMock, patch

from support_agent.learning.event import ConversationEvent, MessageRecord
from support_agent.learning.tier3.cross_customer_patterns import run as run_cross_customer
from support_agent.learning.tier3.product_knowledge import run as run_product_knowledge
from support_agent.learning.tier3.affinity_graph import run as run_affinity
from support_agent.learning.tier3.return_risk import run as run_return_risk
from support_agent.learning.tier3.social_graph import run as run_social_graph
from support_agent.learning.tier3.escalation_profiler import run as run_escalation_profiler
from support_agent.learning.tier3.seasonal_patterns import run as run_seasonal
from support_agent.learning.tier3.agent_skill_gaps import run as run_skill_gaps
from support_agent.learning.tier3.language_adaptation import run as run_language
from support_agent.learning.tier3.gifting_detector import run as run_gifting
from support_agent.learning.tier3.channel_continuity import run as run_channel
from support_agent.learning.tier3.urgency_calibrator import run as run_urgency
from support_agent.memory.client import MemoryClient


def _make_event(**overrides) -> ConversationEvent:
    defaults = {
        "conversation_id": "conv_t3_001",
        "customer_id": "cust_t3_001",
        "channel": "email",
        "messages": [MessageRecord(role="user", content="I want to return this item.")],
        "resolved": True,
        "resolution_action": "return_approved",
        "issue_type": "return",
    }
    defaults.update(overrides)
    return ConversationEvent(**defaults)


def _mock_memory() -> MemoryClient:
    m = MagicMock(spec=MemoryClient)
    m.find_records.return_value = []
    m.create_record.return_value = {"id": "rec_t3_001"}
    m.upsert_record.return_value = {"id": "rec_t3_001"}
    return m


# --- cross_customer_patterns ---

def test_cross_customer_skips_when_no_issue_type():
    memory = _mock_memory()
    event = _make_event(issue_type=None)
    run_cross_customer(event, memory)
    memory.find_records.assert_not_called()


def test_cross_customer_no_pattern_below_threshold():
    memory = _mock_memory()
    memory.find_records.return_value = [{"product_id": "p1"}] * 3  # Only 3, need >= 5

    event = _make_event()
    run_cross_customer(event, memory)
    memory.upsert_record.assert_not_called()


def test_cross_customer_creates_pattern_at_threshold():
    memory = _mock_memory()
    memory.find_records.return_value = [{"product_id": "p1"}] * 6

    event = _make_event()
    run_cross_customer(event, memory)

    memory.upsert_record.assert_called_once()
    call_args = memory.upsert_record.call_args
    assert call_args[0][0] == "PATTERN_DETECTION"
    assert call_args[0][1]["frequency"] == 6


def test_cross_customer_flags_when_count_exceeds_10():
    memory = _mock_memory()
    memory.find_records.return_value = [{"product_id": "p1"}] * 12

    event = _make_event()
    run_cross_customer(event, memory)

    call_args = memory.upsert_record.call_args
    assert call_args[0][1]["flagged"] is True


# --- product_knowledge ---

def test_product_knowledge_skips_when_not_resolved():
    memory = _mock_memory()
    event = _make_event(resolved=False, messages=[])
    run_product_knowledge(event, memory)
    memory.create_record.assert_not_called()


def test_product_knowledge_skips_when_no_messages():
    memory = _mock_memory()
    event = _make_event(resolved=True, messages=[])
    run_product_knowledge(event, memory)
    memory.create_record.assert_not_called()


def test_product_knowledge_calls_llm_and_creates_record():
    memory = _mock_memory()
    event = _make_event(
        resolved=True,
        messages=[MessageRecord(role="user", content="How does the return policy work?")],
    )

    mock_llm_response = MagicMock()
    mock_llm_response.content = '{"product": "general", "question": "How does the return policy work?", "answer": "Returns accepted within 30 days."}'

    with patch("support_agent.learning.tier3.product_knowledge.ChatOpenAI") as MockLLM:
        MockLLM.return_value.invoke.return_value = mock_llm_response
        run_product_knowledge(event, memory)

    memory.create_record.assert_called_once()
    call_args = memory.create_record.call_args
    assert call_args[0][0] == "PRODUCT_KNOWLEDGE"
    assert call_args[0][1]["question"] == "How does the return policy work?"


def test_product_knowledge_skips_when_llm_returns_skip():
    memory = _mock_memory()
    event = _make_event(
        resolved=True,
        messages=[MessageRecord(role="user", content="Hi there!")],
    )

    mock_llm_response = MagicMock()
    mock_llm_response.content = '{"skip": true}'

    with patch("support_agent.learning.tier3.product_knowledge.ChatOpenAI") as MockLLM:
        MockLLM.return_value.invoke.return_value = mock_llm_response
        run_product_knowledge(event, memory)

    memory.create_record.assert_not_called()


def test_product_knowledge_handles_invalid_json():
    memory = _mock_memory()
    event = _make_event(
        resolved=True,
        messages=[MessageRecord(role="user", content="Test message")],
    )

    mock_llm_response = MagicMock()
    mock_llm_response.content = "not valid json"

    with patch("support_agent.learning.tier3.product_knowledge.ChatOpenAI") as MockLLM:
        MockLLM.return_value.invoke.return_value = mock_llm_response
        run_product_knowledge(event, memory)

    memory.create_record.assert_not_called()


# --- affinity_graph ---

def test_affinity_graph_no_update_when_no_product_keywords():
    memory = _mock_memory()
    event = _make_event(messages=[MessageRecord(role="user", content="Hello, I need help.")])
    run_affinity(event, memory)
    memory.upsert_record.assert_not_called()


def test_affinity_graph_updates_on_product_keyword():
    memory = _mock_memory()
    memory.find_records.return_value = []  # No existing record
    event = _make_event(
        messages=[MessageRecord(role="user", content="I want to return this product.")],
        issue_type="return",
    )
    run_affinity(event, memory)

    memory.upsert_record.assert_called_once()
    call_args = memory.upsert_record.call_args
    assert call_args[0][0] == "PRODUCT_AFFINITY"
    assert call_args[0][1]["score"] == 0.1


def test_affinity_graph_increments_existing_score():
    memory = _mock_memory()
    memory.find_records.return_value = [{"score": 0.5, "browse_count": 5}]
    event = _make_event(
        messages=[MessageRecord(role="user", content="I have a question about my order.")],
        issue_type="order",
    )
    run_affinity(event, memory)

    call_args = memory.upsert_record.call_args
    assert call_args[0][1]["score"] == 0.6
    assert call_args[0][1]["browse_count"] == 6


# --- return_risk ---

def test_return_risk_skips_when_no_returns():
    memory = _mock_memory()
    memory.find_records.return_value = []
    event = _make_event()
    run_return_risk(event, memory)
    # With no returns, should return early without logging
    assert memory.find_records.call_count == 1


def test_return_risk_calculates_ratio():
    memory = _mock_memory()
    returns = [{"id": f"ret_{i}"} for i in range(3)]
    resolutions = [{"id": f"res_{i}"} for i in range(10)]
    memory.find_records.side_effect = [returns, resolutions]

    event = _make_event()
    run_return_risk(event, memory)
    # No exception, just logs
    assert memory.find_records.call_count == 2


# --- social_graph ---

def test_social_graph_runs_without_error():
    memory = _mock_memory()
    event = _make_event()
    run_social_graph(event, memory)
    # Placeholder — no memory calls expected
    memory.create_record.assert_not_called()
    memory.upsert_record.assert_not_called()


# --- escalation_profiler ---

def test_escalation_profiler_skips_non_escalated():
    memory = _mock_memory()
    event = _make_event(escalated=False, escalated_to=None)
    run_escalation_profiler(event, memory)
    memory.upsert_record.assert_not_called()


def test_escalation_profiler_skips_when_no_agent_id():
    memory = _mock_memory()
    event = _make_event(escalated=True, escalated_to=None)
    run_escalation_profiler(event, memory)
    memory.upsert_record.assert_not_called()


def test_escalation_profiler_records_escalation():
    memory = _mock_memory()
    event = _make_event(escalated=True, escalated_to="agent_42", issue_type="billing", resolved=True)
    run_escalation_profiler(event, memory)

    memory.upsert_record.assert_called_once()
    call_args = memory.upsert_record.call_args
    assert call_args[0][0] == "ESCALATION_PROFILE"
    assert call_args[0][1]["human_agent_id"] == "agent_42"
    assert call_args[0][1]["category"] == "billing"
    assert call_args[0][1]["resolved"] is True


# --- seasonal_patterns ---

def test_seasonal_patterns_records_month():
    memory = _mock_memory()
    event = _make_event(issue_type="shipping")
    run_seasonal(event, memory)

    memory.upsert_record.assert_called_once()
    call_args = memory.upsert_record.call_args
    assert call_args[0][0] == "PATTERN_DETECTION"
    assert "seasonal_month_" in call_args[0][1]["trend"]


def test_seasonal_patterns_uses_general_when_no_issue_type():
    memory = _mock_memory()
    event = _make_event(issue_type=None)
    run_seasonal(event, memory)

    call_args = memory.upsert_record.call_args
    assert "general" in call_args[0][1]["trend"]


# --- agent_skill_gaps ---

def test_skill_gaps_skips_resolved():
    memory = _mock_memory()
    event = _make_event(resolved=True)
    run_skill_gaps(event, memory)
    memory.create_record.assert_not_called()


def test_skill_gaps_records_when_unresolved():
    memory = _mock_memory()
    event = _make_event(resolved=False, issue_type="billing", escalated=True)
    run_skill_gaps(event, memory)

    memory.create_record.assert_called_once()
    call_args = memory.create_record.call_args
    assert call_args[0][0] == "AGENT_SKILL_GAP"
    assert call_args[0][1]["issue_type"] == "billing"
    assert call_args[0][1]["escalated"] is True


def test_skill_gaps_uses_unknown_when_no_issue_type():
    memory = _mock_memory()
    event = _make_event(resolved=False, issue_type=None)
    run_skill_gaps(event, memory)

    call_args = memory.create_record.call_args
    assert call_args[0][1]["issue_type"] == "unknown"


# --- language_adaptation ---

def test_language_adaptation_runs_without_error():
    memory = _mock_memory()
    event = _make_event()
    run_language(event, memory)
    # Placeholder — no memory calls expected
    memory.create_record.assert_not_called()
    memory.upsert_record.assert_not_called()


# --- gifting_detector ---

def test_gifting_detector_no_match_without_keywords():
    memory = _mock_memory()
    event = _make_event(messages=[MessageRecord(role="user", content="Where is my order?")])
    run_gifting(event, memory)
    memory.upsert_record.assert_not_called()


def test_gifting_detector_detects_gift_keyword():
    memory = _mock_memory()
    event = _make_event(messages=[MessageRecord(role="user", content="I'm buying this as a gift for my friend.")])
    run_gifting(event, memory)

    memory.upsert_record.assert_called_once()
    call_args = memory.upsert_record.call_args
    assert call_args[0][0] == "PREFERENCE"
    assert call_args[0][1]["has_gift_history"] is True


def test_gifting_detector_detects_birthday_keyword():
    memory = _mock_memory()
    event = _make_event(messages=[MessageRecord(role="user", content="This is for a birthday surprise.")])
    run_gifting(event, memory)

    memory.upsert_record.assert_called_once()


def test_gifting_detector_only_records_once_per_event():
    memory = _mock_memory()
    event = _make_event(messages=[
        MessageRecord(role="user", content="It's a gift"),
        MessageRecord(role="user", content="Also a present"),
    ])
    run_gifting(event, memory)
    # Should return after first match
    assert memory.upsert_record.call_count == 1


# --- channel_continuity ---

def test_channel_continuity_records_last_channel():
    memory = _mock_memory()
    event = _make_event(channel="email")
    run_channel(event, memory)

    memory.upsert_record.assert_called_once()
    call_args = memory.upsert_record.call_args
    assert call_args[0][0] == "PREFERENCE"
    assert call_args[0][1]["last_channel"] == "email"


def test_channel_continuity_uses_event_channel():
    memory = _mock_memory()
    event = _make_event(channel="phone")
    run_channel(event, memory)

    call_args = memory.upsert_record.call_args
    assert call_args[0][1]["last_channel"] == "phone"


# --- urgency_calibrator ---

def test_urgency_calibrator_skips_non_escalated():
    memory = _mock_memory()
    event = _make_event(escalated=False)
    run_urgency(event, memory)
    memory.upsert_record.assert_not_called()


def test_urgency_calibrator_records_first_escalation():
    memory = _mock_memory()
    memory.find_records.return_value = []  # No existing profile
    event = _make_event(escalated=True)
    run_urgency(event, memory)

    memory.upsert_record.assert_called_once()
    call_args = memory.upsert_record.call_args
    assert call_args[0][0] == "URGENCY_PROFILE"
    assert call_args[0][1]["escalation_count"] == 1
    assert call_args[0][1]["avg_genuine"] is True


def test_urgency_calibrator_increments_count():
    memory = _mock_memory()
    memory.find_records.return_value = [{"escalation_count": 2}]
    event = _make_event(escalated=True)
    run_urgency(event, memory)

    call_args = memory.upsert_record.call_args
    assert call_args[0][1]["escalation_count"] == 3
    assert call_args[0][1]["avg_genuine"] is True


def test_urgency_calibrator_marks_not_genuine_after_many_escalations():
    memory = _mock_memory()
    memory.find_records.return_value = [{"escalation_count": 3}]
    event = _make_event(escalated=True)
    run_urgency(event, memory)

    call_args = memory.upsert_record.call_args
    assert call_args[0][1]["escalation_count"] == 4
    assert call_args[0][1]["avg_genuine"] is False
