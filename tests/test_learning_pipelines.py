from unittest.mock import MagicMock

from support_agent.learning.event import ConversationEvent, MessageRecord
from support_agent.learning.orchestrator import PipelineOrchestrator
from support_agent.learning.queue import EventQueue
from support_agent.learning.tier1.resolution_effectiveness import run as run_resolution
from support_agent.learning.tier1.self_correction import run as run_self_correction
from support_agent.learning.tier1.micro_frustration import run as run_micro_frustration
from support_agent.learning.tier1.expectation_reconciler import run as run_expectation
from support_agent.memory.client import MemoryClient


def _make_event(**overrides) -> ConversationEvent:
    defaults = {
        "conversation_id": "conv_001",
        "customer_id": "cust_001",
        "channel": "chat",
        "messages": [MessageRecord(role="user", content="Where is my order?")],
        "resolved": True,
        "resolution_action": "provided_tracking",
    }
    defaults.update(overrides)
    return ConversationEvent(**defaults)


def _mock_memory() -> MemoryClient:
    m = MagicMock(spec=MemoryClient)
    m.find_records.return_value = []
    m.create_record.return_value = {"id": "rec_001"}
    m.upsert_record.return_value = {"id": "rec_001"}
    return m


def test_event_queue_in_memory():
    q = EventQueue()
    q._redis = False  # Force in-memory mode
    event = _make_event()
    q.push(event)
    assert q.size() == 1
    popped = q.pop()
    assert popped["customer_id"] == "cust_001"
    assert q.size() == 0


def test_event_queue_pop_empty():
    q = EventQueue()
    q._redis = False
    assert q.pop() is None


def test_resolution_effectiveness_records():
    memory = _mock_memory()
    event = _make_event(resolved=True, escalated=False, resolution_action="refund")
    run_resolution(event, memory)
    memory.create_record.assert_called_once()
    call_args = memory.create_record.call_args
    assert call_args[0][0] == "RESOLUTION"
    assert call_args[0][1]["effective"] is True


def test_resolution_effectiveness_skips_no_action():
    memory = _mock_memory()
    event = _make_event(resolution_action=None)
    run_resolution(event, memory)
    memory.create_record.assert_not_called()


def test_self_correction_logs_corrections():
    memory = _mock_memory()
    event = _make_event(corrections_made=[{"wrong": "2 days", "right": "5 days", "topic": "shipping"}])
    run_self_correction(event, memory)
    memory.create_record.assert_called_once()
    call_args = memory.create_record.call_args
    assert call_args[0][0] == "SELF_CORRECTION"


def test_self_correction_skips_no_corrections():
    memory = _mock_memory()
    event = _make_event(corrections_made=[])
    run_self_correction(event, memory)
    memory.create_record.assert_not_called()


def test_micro_frustration_increments_on_unresolved():
    memory = _mock_memory()
    event = _make_event(resolved=False)
    run_micro_frustration(event, memory)
    memory.upsert_record.assert_called_once()
    call_args = memory.upsert_record.call_args
    assert call_args[0][1]["compound_score"] == 2


def test_micro_frustration_skips_happy_resolution():
    memory = _mock_memory()
    event = _make_event(resolved=True, csat_score=5.0)
    run_micro_frustration(event, memory)
    memory.upsert_record.assert_not_called()


def test_expectation_reconciler_logs_promises():
    memory = _mock_memory()
    event = _make_event(promises_made=[{"promise": "Refund in 3 days", "deadline": "2026-06-29"}])
    run_expectation(event, memory)
    memory.create_record.assert_called_once()
    call_args = memory.create_record.call_args
    assert call_args[0][0] == "EXPECTATION_LOG"


def test_expectation_reconciler_skips_no_promises():
    memory = _mock_memory()
    event = _make_event(promises_made=[])
    run_expectation(event, memory)
    memory.create_record.assert_not_called()


def test_orchestrator_runs_tier1():
    memory = _mock_memory()
    orchestrator = PipelineOrchestrator(memory=memory)
    event = _make_event(
        resolved=True,
        resolution_action="tracking_provided",
        corrections_made=[],
        promises_made=[],
    )
    # Tier1 pipelines that need LLM will fail without API key, but orchestrator catches errors
    results = orchestrator.run_tier1(event)
    assert isinstance(results, dict)
    assert "resolution_effectiveness" in results
    # The non-LLM pipelines should succeed
    assert results["resolution_effectiveness"] is True
    assert results["self_correction"] is True
