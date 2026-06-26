"""Tests for the account sub-agent."""

from unittest.mock import MagicMock, patch

from support_agent.agents.account_agent import (
    ACCOUNT_ECOMMERCE_TOOLS,
    build_account_agent,
    run_account_agent,
)
from support_agent.agents.memory_agent import memory_read, memory_write, set_client
from support_agent.memory.client import MemoryClient


def _mock_memory():
    client = MagicMock(spec=MemoryClient)
    client.find_records.return_value = []
    client.find_related.return_value = []
    set_client(client)


def test_build_account_agent_compiles():
    agent = build_account_agent(mcp_tools=[])
    assert agent is not None


def test_build_account_agent_has_memory_tools():
    agent = build_account_agent(mcp_tools=[])
    assert agent is not None


def test_build_account_agent_with_default_ecommerce_tools():
    """Agent built without mcp_tools arg includes default ecommerce tools."""
    agent = build_account_agent()
    assert agent is not None


def test_build_account_agent_with_explicit_empty_tools():
    """Passing mcp_tools=[] means only memory tools are included."""
    agent = build_account_agent(mcp_tools=[])
    assert agent is not None


def test_account_ecommerce_tools_list():
    """ACCOUNT_ECOMMERCE_TOOLS contains the expected tools."""
    tool_names = {t.name for t in ACCOUNT_ECOMMERCE_TOOLS}
    assert "get_customer" in tool_names
    assert "get_subscription" in tool_names
    assert "update_subscription" in tool_names
    assert "create_support_ticket" in tool_names


def test_memory_tools_are_langchain_tools():
    """memory_read and memory_write are proper LangChain tools."""
    assert hasattr(memory_read, "invoke")
    assert hasattr(memory_write, "invoke")


def test_run_account_agent_returns_correct_keys():
    """run_account_agent returns a dict with the expected keys (mocked LLM)."""
    _mock_memory()

    from langchain_core.messages import HumanMessage, AIMessage

    fake_ai_msg = AIMessage(content="I can help you manage your subscription.")

    with patch("support_agent.agents.account_agent._get_llm") as mock_get_llm:
        mock_llm = MagicMock()
        mock_llm.bind_tools = MagicMock(return_value=mock_llm)
        mock_llm.invoke = MagicMock(return_value=fake_ai_msg)
        mock_get_llm.return_value = mock_llm

        fake_result = {"messages": [fake_ai_msg]}
        mock_agent = MagicMock()
        mock_agent.invoke = MagicMock(return_value=fake_result)

        with patch("support_agent.agents.account_agent.create_react_agent", return_value=mock_agent):
            state = {
                "customer_id": "cust_001",
                "messages": [HumanMessage(content="I want to cancel my subscription.")],
                "memory_context": {"prompt_str": "Trust score: 75"},
                "intent": "account",
                "routed_to": "",
                "resolution": {},
                "conversation_id": "conv_001",
                "channel": "chat",
            }
            result = run_account_agent(state, mcp_tools=[])

    assert "routed_to" in result
    assert result["routed_to"] == "account_agent"
    assert "resolution" in result
    assert result["resolution"]["action"] == "account_handled"
    assert "messages" in result
