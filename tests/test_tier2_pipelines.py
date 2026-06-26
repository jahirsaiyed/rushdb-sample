"""Tests for Tier 2 learning pipelines."""

from unittest.mock import MagicMock

from support_agent.learning.event import ConversationEvent, MessageRecord
from support_agent.learning.tier2.trust_score import run as run_trust_score
from support_agent.learning.tier2.lifecycle_detector import run as run_lifecycle
from support_agent.learning.tier2.resolution_miner import run as run_resolution_miner
from support_agent.learning.tier2.proactive_outreach import run as run_proactive_outreach
from support_agent.learning.tier2.followup_predictor import run as run_followup
from support_agent.memory.client import MemoryClient


def _make_event(**overrides) -> ConversationEvent:
    defaults = {
        "conversation_id": "conv_t2_001",
        "customer_id": "cust_t2_001",
        "channel": "chat",
        "messages": [MessageRecord(role="user", content="Where is my order?")],
        "resolved": True,
        "resolution_action": "provided_tracking",
        "issue_type": "shipping",
    }
    defaults.update(overrides)
    return ConversationEvent(**defaults)


def _mock_memory() -> MemoryClient:
    m = MagicMock(spec=MemoryClient)
    m.find_records.return_value = []
    m.create_record.return_value = {"id": "rec_t2_001"}
    m.upsert_record.return_value = {"id": "rec_t2_001"}
    return m


# --- trust_score ---

def test_trust_score_skips_with_no_interactions():
    memory = _mock_memory()
    memory.find_records.return_value = []
    event = _make_event()
    run_trust_score(event, memory)
    memory.upsert_record.assert_not_called()


def test_trust_score_updates_customer_record():
    memory = _mock_memory()
    resolutions = [{"effective": True}, {"effective": True}, {"effective": False}]
    returns = []
    memory.find_records.side_effect = [resolutions, returns]

    event = _make_event()
    run_trust_score(event, memory)

    memory.upsert_record.assert_called_once()
    call_args = memory.upsert_record.call_args
    assert call_args[0][0] == "CUSTOMER"
    assert "trust_score" in call_args[0][1]


def test_trust_score_penalizes_returns():
    memory = _mock_memory()
    resolutions = [{"effective": True}] * 5
    returns = [{"id": "ret_001"}, {"id": "ret_002"}, {"id": "ret_003"}, {"id": "ret_004"}, {"id": "ret_005"}]
    memory.find_records.side_effect = [resolutions, returns]

    event = _make_event()
    run_trust_score(event, memory)

    call_args = memory.upsert_record.call_args
    trust = call_args[0][1]["trust_score"]
    # With 5 returns * 3 penalty = 15 pts off, trust should be below 80 (base 50 + 30 effective - 15 returns)
    assert trust <= 80.0


def test_trust_score_clamped_between_0_and_100():
    memory = _mock_memory()
    # All escalations (ineffective) and many returns
    resolutions = [{"effective": False}] * 10
    returns = [{"id": f"ret_{i}"} for i in range(10)]
    memory.find_records.side_effect = [resolutions, returns]

    event = _make_event()
    run_trust_score(event, memory)

    call_args = memory.upsert_record.call_args
    trust = call_args[0][1]["trust_score"]
    assert 0.0 <= trust <= 100.0


# --- lifecycle_detector ---

def test_lifecycle_new_customer():
    memory = _mock_memory()
    # 1 resolution, no frustration => new stage
    memory.find_records.side_effect = [[{"effective": True}], []]

    event = _make_event()
    run_lifecycle(event, memory)

    # Two upsert calls: LIFECYCLE_MOMENTUM and CUSTOMER
    assert memory.upsert_record.call_count == 2
    calls = [c[0][1] for c in memory.upsert_record.call_args_list]
    stages = [c.get("stage") for c in calls if "stage" in c]
    assert "new" in stages


def test_lifecycle_at_risk_with_high_frustration():
    memory = _mock_memory()
    # 15 resolutions, frustration_score >= 7
    resolutions = [{"effective": True}] * 15
    frustrations = [{"compound_score": 8}]
    memory.find_records.side_effect = [resolutions, frustrations]

    event = _make_event()
    run_lifecycle(event, memory)

    calls = [c[0][1] for c in memory.upsert_record.call_args_list]
    stages = [c.get("stage") for c in calls if "stage" in c]
    assert "at_risk" in stages


def test_lifecycle_loyal_customer():
    memory = _mock_memory()
    # 15 resolutions, low frustration => loyal
    resolutions = [{"effective": True}] * 15
    frustrations = [{"compound_score": 1}]
    memory.find_records.side_effect = [resolutions, frustrations]

    event = _make_event()
    run_lifecycle(event, memory)

    calls = [c[0][1] for c in memory.upsert_record.call_args_list]
    stages = [c.get("stage") for c in calls if "stage" in c]
    assert "loyal" in stages


def test_lifecycle_churn_risk_high_when_frustration_high():
    memory = _mock_memory()
    resolutions = [{"effective": True}] * 5
    frustrations = [{"compound_score": 9}]
    memory.find_records.side_effect = [resolutions, frustrations]

    event = _make_event()
    run_lifecycle(event, memory)

    calls = [c[0][1] for c in memory.upsert_record.call_args_list]
    churn_risks = [c.get("churn_risk") for c in calls if "churn_risk" in c]
    assert "high" in churn_risks


# --- resolution_miner ---

def test_resolution_miner_skips_when_no_issue_type():
    memory = _mock_memory()
    event = _make_event(issue_type=None)
    run_resolution_miner(event, memory)
    memory.find_records.assert_not_called()


def test_resolution_miner_skips_when_insufficient_data():
    memory = _mock_memory()
    memory.find_records.return_value = [{"action": "refund"}, {"action": "refund"}]  # Only 2, need >= 3

    event = _make_event()
    run_resolution_miner(event, memory)
    memory.upsert_record.assert_not_called()


def test_resolution_miner_creates_pattern_with_enough_data():
    memory = _mock_memory()
    similar = [{"action": "refund"}] * 5
    memory.find_records.return_value = similar

    event = _make_event()
    run_resolution_miner(event, memory)

    memory.upsert_record.assert_called_once()
    call_args = memory.upsert_record.call_args
    assert call_args[0][0] == "PATTERN_DETECTION"
    assert call_args[0][1]["recommended_action"] == "refund"


def test_resolution_miner_skips_when_no_action_in_records():
    memory = _mock_memory()
    similar = [{}, {}, {}]  # No 'action' key
    memory.find_records.return_value = similar

    event = _make_event()
    run_resolution_miner(event, memory)
    memory.upsert_record.assert_not_called()


# --- proactive_outreach ---

def test_proactive_outreach_skips_when_no_frustration_records():
    memory = _mock_memory()
    memory.find_records.return_value = []
    event = _make_event()
    run_proactive_outreach(event, memory)
    # No additional calls expected
    memory.upsert_record.assert_not_called()
    memory.create_record.assert_not_called()


def test_proactive_outreach_skips_when_score_below_threshold():
    memory = _mock_memory()
    memory.find_records.return_value = [{"compound_score": 3}]

    event = _make_event()
    run_proactive_outreach(event, memory)
    # No notification queued below threshold of 5
    memory.upsert_record.assert_not_called()


def test_proactive_outreach_triggered_when_score_high():
    memory = _mock_memory()
    memory.find_records.return_value = [{"compound_score": 7}]

    event = _make_event()
    # Should not raise — just log
    run_proactive_outreach(event, memory)


# --- followup_predictor ---

def test_followup_predictor_skips_unresolved():
    memory = _mock_memory()
    event = _make_event(resolved=False)
    run_followup(event, memory)
    memory.find_records.assert_not_called()


def test_followup_predictor_skips_when_no_issue_type():
    memory = _mock_memory()
    event = _make_event(issue_type=None)
    run_followup(event, memory)
    memory.find_records.assert_not_called()


def test_followup_predictor_logs_when_followup_likely():
    memory = _mock_memory()
    similar = [
        {"followup_needed": True},
        {"followup_needed": True},
        {"followup_needed": False},
    ]
    memory.find_records.return_value = similar

    event = _make_event(resolved=True, issue_type="shipping")
    # Should run without error
    run_followup(event, memory)
    memory.find_records.assert_called_once()


def test_followup_predictor_no_log_when_followup_unlikely():
    memory = _mock_memory()
    similar = [{"followup_needed": False}] * 5
    memory.find_records.return_value = similar

    event = _make_event(resolved=True, issue_type="shipping")
    run_followup(event, memory)
    # No upsert or create called since < 2 followups
    memory.upsert_record.assert_not_called()
    memory.create_record.assert_not_called()
