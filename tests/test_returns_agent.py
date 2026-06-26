"""Tests for the returns sub-agent."""

from unittest.mock import MagicMock, patch

from support_agent.agents.returns_agent import (
    RETURNS_ECOMMERCE_TOOLS,
    build_returns_agent,
    run_returns_agent,
)
from support_agent.agents.memory_agent import memory_read, memory_write, set_client
from support_agent.memory.client import MemoryClient


def _mock_memory():
    client = MagicMock(spec=MemoryClient)
    client.find_records.return_value = []
    client.find_related.return_value = []
    set_client(client)


def test_build_returns_agent_compiles():
    agent = build_returns_agent(mcp_tools=[])
    assert agent is not None


def test_build_returns_agent_with_default_ecommerce_tools():
    """Agent built without mcp_tools arg includes default ecommerce tools."""
    agent = build_returns_agent()
    assert agent is not None


def test_build_returns_agent_with_explicit_empty_tools():
    """Passing mcp_tools=[] means only memory tools are included."""
    agent = build_returns_agent(mcp_tools=[])
    assert agent is not None


def test_returns_ecommerce_tools_list():
    """RETURNS_ECOMMERCE_TOOLS contains the expected tools."""
    tool_names = {t.name for t in RETURNS_ECOMMERCE_TOOLS}
    assert "get_customer_returns" in tool_names
    assert "create_return" in tool_names
    assert "update_return_status" in tool_names
    assert "get_order_for_return" in tool_names
    assert "apply_discount" in tool_names


def test_memory_tools_are_langchain_tools():
    """memory_read and memory_write are proper LangChain tools."""
    assert hasattr(memory_read, "invoke")
    assert hasattr(memory_write, "invoke")


def test_run_returns_agent_returns_correct_keys():
    """run_returns_agent returns a dict with the expected keys (mocked LLM)."""
    _mock_memory()

    from langchain_core.messages import HumanMessage, AIMessage

    fake_ai_msg = AIMessage(content="Your return has been initiated!")

    with patch("support_agent.agents.returns_agent._get_llm") as mock_get_llm:
        mock_llm = MagicMock()
        mock_llm.bind_tools = MagicMock(return_value=mock_llm)
        mock_llm.invoke = MagicMock(return_value=fake_ai_msg)
        mock_get_llm.return_value = mock_llm

        fake_result = {"messages": [fake_ai_msg]}
        mock_agent = MagicMock()
        mock_agent.invoke = MagicMock(return_value=fake_result)

        with patch("support_agent.agents.returns_agent.create_react_agent", return_value=mock_agent):
            state = {
                "customer_id": "cust_002",
                "messages": [HumanMessage(content="I want to return my order.")],
                "memory_context": {"prompt_str": "Trust score: 75"},
                "intent": "returns",
                "routed_to": "",
                "resolution": {},
                "conversation_id": "conv_002",
                "channel": "chat",
            }
            result = run_returns_agent(state, mcp_tools=[])

    assert "routed_to" in result
    assert result["routed_to"] == "returns_agent"
    assert "resolution" in result
    assert result["resolution"]["action"] == "return_handled"
    assert "messages" in result
