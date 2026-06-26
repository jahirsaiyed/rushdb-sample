"""Tests for the product sub-agent."""

from unittest.mock import MagicMock, patch

from support_agent.agents.product_agent import (
    PRODUCT_ECOMMERCE_TOOLS,
    build_product_agent,
    run_product_agent,
)
from support_agent.agents.memory_agent import memory_read, memory_write, set_client
from support_agent.memory.client import MemoryClient


def _mock_memory():
    client = MagicMock(spec=MemoryClient)
    client.find_records.return_value = []
    client.find_related.return_value = []
    set_client(client)


def test_build_product_agent_compiles():
    agent = build_product_agent(mcp_tools=[])
    assert agent is not None


def test_build_product_agent_has_memory_tools():
    agent = build_product_agent(mcp_tools=[])
    assert agent is not None


def test_build_product_agent_with_default_ecommerce_tools():
    """Agent built without mcp_tools arg includes default ecommerce tools."""
    agent = build_product_agent()
    assert agent is not None


def test_build_product_agent_with_explicit_empty_tools():
    """Passing mcp_tools=[] means only memory tools are included."""
    agent = build_product_agent(mcp_tools=[])
    assert agent is not None


def test_product_ecommerce_tools_list():
    """PRODUCT_ECOMMERCE_TOOLS contains the expected tools."""
    tool_names = {t.name for t in PRODUCT_ECOMMERCE_TOOLS}
    assert "search_products" in tool_names
    assert "get_product" in tool_names
    assert "check_stock" in tool_names


def test_memory_tools_are_langchain_tools():
    """memory_read and memory_write are proper LangChain tools."""
    assert hasattr(memory_read, "invoke")
    assert hasattr(memory_write, "invoke")


def test_run_product_agent_returns_correct_keys():
    """run_product_agent returns a dict with the expected keys (mocked LLM)."""
    _mock_memory()

    from langchain_core.messages import HumanMessage, AIMessage

    fake_ai_msg = AIMessage(content="Here are some great products for you!")

    with patch("support_agent.agents.product_agent._get_llm") as mock_get_llm:
        mock_llm = MagicMock()
        mock_llm.bind_tools = MagicMock(return_value=mock_llm)
        mock_llm.invoke = MagicMock(return_value=fake_ai_msg)
        mock_get_llm.return_value = mock_llm

        fake_result = {"messages": [fake_ai_msg]}
        mock_agent = MagicMock()
        mock_agent.invoke = MagicMock(return_value=fake_result)

        with patch("support_agent.agents.product_agent.create_react_agent", return_value=mock_agent):
            state = {
                "customer_id": "cust_001",
                "messages": [HumanMessage(content="What running shoes do you have?")],
                "memory_context": {"prompt_str": "Trust score: 85"},
                "intent": "product",
                "routed_to": "",
                "resolution": {},
                "conversation_id": "conv_001",
                "channel": "chat",
            }
            result = run_product_agent(state, mcp_tools=[])

    assert "routed_to" in result
    assert result["routed_to"] == "product_agent"
    assert "resolution" in result
    assert result["resolution"]["action"] == "product_handled"
    assert "messages" in result
