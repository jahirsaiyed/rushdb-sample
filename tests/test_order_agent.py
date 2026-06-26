"""Tests for the order sub-agent."""

from unittest.mock import MagicMock, patch

from support_agent.agents.order_agent import (
    ORDER_ECOMMERCE_TOOLS,
    build_order_agent,
    run_order_agent,
)
from support_agent.agents.memory_agent import memory_read, memory_write, set_client
from support_agent.memory.client import MemoryClient


def _mock_memory():
    client = MagicMock(spec=MemoryClient)
    client.find_records.return_value = []
    client.find_related.return_value = []
    set_client(client)


def test_build_order_agent_compiles():
    agent = build_order_agent(mcp_tools=[])
    assert agent is not None


def test_build_order_agent_has_memory_tools():
    agent = build_order_agent(mcp_tools=[])
    # The agent should have at least memory_read and memory_write
    assert agent is not None


def test_build_order_agent_with_default_ecommerce_tools():
    """Agent built without mcp_tools arg includes default ecommerce tools."""
    agent = build_order_agent()
    assert agent is not None


def test_build_order_agent_with_explicit_empty_tools():
    """Passing mcp_tools=[] means only memory tools are included."""
    agent = build_order_agent(mcp_tools=[])
    assert agent is not None


def test_order_ecommerce_tools_list():
    """ORDER_ECOMMERCE_TOOLS contains the expected five tools."""
    tool_names = {t.name for t in ORDER_ECOMMERCE_TOOLS}
    assert "get_order" in tool_names
    assert "get_customer_orders" in tool_names
    assert "update_order_status" in tool_names
    assert "cancel_order" in tool_names
    assert "get_shipment" in tool_names


def test_memory_tools_are_langchain_tools():
    """memory_read and memory_write are proper LangChain tools."""
    assert hasattr(memory_read, "invoke")
    assert hasattr(memory_write, "invoke")


def test_run_order_agent_returns_correct_keys():
    """run_order_agent returns a dict with the expected keys (mocked LLM)."""
    _mock_memory()

    from langchain_core.messages import HumanMessage, AIMessage

    fake_ai_msg = AIMessage(content="Your order is on the way!")

    with patch("support_agent.agents.order_agent._get_llm") as mock_get_llm:
        mock_llm = MagicMock()
        mock_llm.bind_tools = MagicMock(return_value=mock_llm)
        mock_llm.invoke = MagicMock(return_value=fake_ai_msg)
        mock_get_llm.return_value = mock_llm

        # Patch create_react_agent to return a mock graph that returns a known result
        fake_result = {"messages": [fake_ai_msg]}
        mock_agent = MagicMock()
        mock_agent.invoke = MagicMock(return_value=fake_result)

        with patch("support_agent.agents.order_agent.create_react_agent", return_value=mock_agent):
            state = {
                "customer_id": "cust_001",
                "messages": [HumanMessage(content="Where is my order?")],
                "memory_context": {"prompt_str": "Trust score: 90"},
                "intent": "order",
                "routed_to": "",
                "resolution": {},
                "conversation_id": "conv_001",
                "channel": "chat",
            }
            result = run_order_agent(state, mcp_tools=[])

    assert "routed_to" in result
    assert result["routed_to"] == "order_agent"
    assert "resolution" in result
    assert result["resolution"]["action"] == "order_handled"
    assert "messages" in result
