from unittest.mock import MagicMock, patch

from langchain_core.messages import HumanMessage

from support_agent.agents.supervisor import (
    build_supervisor_graph,
    classify_intent,
    load_memory,
    route_to_agent,
)
from support_agent.agents.memory_agent import set_client
from support_agent.memory.client import MemoryClient


def _setup_mock_memory():
    client = MagicMock(spec=MemoryClient)
    client.find_records.return_value = []
    client.find_related.return_value = []
    set_client(client)


def test_load_memory_returns_context():
    _setup_mock_memory()
    state = {"customer_id": "cust_001", "messages": []}
    result = load_memory(state)
    assert "memory_context" in result
    assert "customer" in result["memory_context"]


def test_load_memory_empty_customer_id():
    state = {"customer_id": "", "messages": []}
    result = load_memory(state)
    assert result["memory_context"] == {}


def test_route_to_agent_order():
    assert route_to_agent({"intent": "order"}) == "order_agent"


def test_route_to_agent_returns():
    assert route_to_agent({"intent": "returns"}) == "returns_agent"


def test_route_to_agent_product():
    assert route_to_agent({"intent": "product"}) == "product_agent"


def test_route_to_agent_account():
    assert route_to_agent({"intent": "account"}) == "account_agent"


def test_route_to_agent_escalate():
    assert route_to_agent({"intent": "escalate"}) == "synthesize"


def test_route_to_agent_unknown_defaults_to_order():
    assert route_to_agent({"intent": "gibberish"}) == "order_agent"


def test_build_supervisor_graph_compiles():
    """Verify the graph compiles without errors."""
    graph = build_supervisor_graph()
    assert graph is not None
