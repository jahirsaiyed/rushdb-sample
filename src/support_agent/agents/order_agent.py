"""Order sub-agent — handles order tracking, modifications, and cancellations."""

import sys
from pathlib import Path

from langchain_core.messages import AIMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from support_agent.agents.memory_agent import memory_read, memory_write
from support_agent.agents.state import SupervisorState
from support_agent.config import get_settings

_PROMPT_PATH = Path(__file__).parent / "prompts" / "order.md"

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
def get_order(order_id: str) -> dict:
    """Get full order details including items."""
    from ecommerce.mcp.tools import get_order as _get_order
    return _get_order(order_id=order_id)


@tool
def get_customer_orders(customer_id: str, status: str = "", limit: int = 20) -> list:
    """List all orders for a customer, optionally filtered by status."""
    from ecommerce.mcp.tools import get_customer_orders as _get_customer_orders
    return _get_customer_orders(customer_id=customer_id, status=status, limit=limit)


@tool
def update_order_status(order_id: str, status: str, reason: str = "") -> dict:
    """Change order status."""
    from ecommerce.mcp.tools import update_order_status as _update_order_status
    return _update_order_status(order_id=order_id, status=status, reason=reason)


@tool
def cancel_order(order_id: str, reason: str = "") -> dict:
    """Cancel an order."""
    from ecommerce.mcp.tools import cancel_order as _cancel_order
    return _cancel_order(order_id=order_id, reason=reason)


@tool
def get_shipment(shipment_id: str = "", order_id: str = "") -> dict:
    """Track a shipment by shipment ID or order ID."""
    from ecommerce.mcp.tools import get_shipment as _get_shipment
    return _get_shipment(shipment_id=shipment_id, order_id=order_id)


# Default ecommerce tools for the order agent
ORDER_ECOMMERCE_TOOLS = [
    get_order,
    get_customer_orders,
    update_order_status,
    cancel_order,
    get_shipment,
]


def _get_llm():
    s = get_settings()
    return ChatOpenAI(model=s.compass_model, api_key=s.compass_api_key, base_url=s.compass_base_url, temperature=0.1)


def build_order_agent(mcp_tools: list | None = None):
    """Build order agent as a ReAct agent with MCP tools + memory tools."""
    tools = [memory_read, memory_write]
    if mcp_tools is not None:
        tools.extend(mcp_tools)
    else:
        tools.extend(ORDER_ECOMMERCE_TOOLS)

    prompt = _PROMPT_PATH.read_text(encoding="utf-8")

    agent = create_react_agent(
        model=_get_llm(),
        tools=tools,
        prompt=prompt,
    )
    return agent


def run_order_agent(state: SupervisorState, mcp_tools: list | None = None) -> dict:
    """Run the order agent and return resolution."""
    agent = build_order_agent(mcp_tools)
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
        else "I couldn't process your order request."
    )

    return {
        "routed_to": "order_agent",
        "resolution": {"action": "order_handled", "message": response_text},
        "messages": [AIMessage(content=response_text)],
    }
