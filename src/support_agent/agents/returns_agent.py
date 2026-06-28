"""Returns sub-agent — handles returns, refunds, and exchanges."""

import sys
from pathlib import Path

from langchain_core.messages import AIMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from support_agent.agents.memory_agent import memory_read, memory_write
from support_agent.agents.state import SupervisorState
from support_agent.config import get_settings

_PROMPT_PATH = Path(__file__).parent / "prompts" / "returns.md"

# ---------------------------------------------------------------------------
# LangChain tool wrappers around ecommerce MCP functions
# ---------------------------------------------------------------------------

def _ensure_ecommerce_importable() -> None:
    """Add ecommerce_server/src to sys.path if not already importable."""
    ecommerce_src = Path(__file__).parents[4] / "ecommerce_server" / "src"
    path_str = str(ecommerce_src)
    if path_str not in sys.path:
        sys.path.insert(0, path_str)


_ensure_ecommerce_importable()


@tool
def get_customer_returns(customer_id: str) -> list:
    """List customer's return history."""
    from ecommerce.mcp.tools import get_customer_returns as _get_customer_returns
    return _get_customer_returns(customer_id=customer_id)


@tool
def create_return(order_id: str, reason: str) -> dict:
    """Initiate a return for an order."""
    from ecommerce.mcp.tools import create_return as _create_return
    return _create_return(order_id=order_id, reason=reason)


@tool
def update_return_status(return_id: str, status: str, refund_amount: float = 0) -> dict:
    """Update return status and optionally set refund amount."""
    from ecommerce.mcp.tools import update_return_status as _update_return_status
    return _update_return_status(return_id=return_id, status=status, refund_amount=refund_amount)


@tool
def get_order_for_return(order_id: str) -> dict:
    """Get order details to check return eligibility."""
    from ecommerce.mcp.tools import get_order as _get_order
    return _get_order(order_id=order_id)


@tool
def apply_discount(customer_id: str, amount: float, reason: str, type: str = "one_time") -> dict:
    """Apply a discount or store credit to a customer."""
    from ecommerce.mcp.tools import apply_discount as _apply_discount
    return _apply_discount(customer_id=customer_id, amount=amount, reason=reason, type=type)


# Default ecommerce tools for the returns agent
RETURNS_ECOMMERCE_TOOLS = [
    get_customer_returns,
    create_return,
    update_return_status,
    get_order_for_return,
    apply_discount,
]


def _get_llm():
    s = get_settings()
    return ChatOpenAI(model=s.compass_model, api_key=s.compass_api_key, base_url=s.compass_base_url, temperature=0.1)


def build_returns_agent(mcp_tools: list | None = None):
    """Build returns agent as a ReAct agent with MCP tools + memory tools."""
    tools = [memory_read, memory_write]
    if mcp_tools is not None:
        tools.extend(mcp_tools)
    else:
        tools.extend(RETURNS_ECOMMERCE_TOOLS)

    prompt = _PROMPT_PATH.read_text(encoding="utf-8")
    return create_react_agent(model=_get_llm(), tools=tools, prompt=prompt)


def run_returns_agent(state: SupervisorState, mcp_tools: list | None = None) -> dict:
    """Run the returns agent and return resolution."""
    agent = build_returns_agent(mcp_tools)
    memory_ctx = state.get("memory_context", {})
    messages = state.get("messages", [])

    prompt_text = _PROMPT_PATH.read_text(encoding="utf-8").replace(
        "{memory_context}", memory_ctx.get("prompt_str", "No memory loaded")
    )

    result = agent.invoke({
        "messages": [SystemMessage(content=prompt_text)] + list(messages),
    })

    last_msg = result["messages"][-1] if result.get("messages") else None
    response_text = (
        last_msg.content
        if last_msg and hasattr(last_msg, "content")
        else "I couldn't process your return request."
    )

    return {
        "routed_to": "returns_agent",
        "resolution": {"action": "return_handled", "message": response_text},
        "messages": [AIMessage(content=response_text)],
    }
