"""Account sub-agent — handles account settings, billing, and subscriptions."""

import sys
from pathlib import Path

from langchain_core.messages import AIMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from support_agent.agents.memory_agent import memory_read, memory_write
from support_agent.agents.state import SupervisorState
from support_agent.config import get_settings

_PROMPT_PATH = Path(__file__).parent / "prompts" / "account.md"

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
def get_customer(customer_id: str = "", email: str = "") -> dict:
    """Look up a customer profile by ID or email."""
    from ecommerce.mcp.tools import get_customer as _get_customer
    return _get_customer(customer_id=customer_id, email=email)


@tool
def get_subscription(subscription_id: str = "", customer_id: str = "") -> dict:
    """Get subscription details by subscription ID or customer ID."""
    from ecommerce.mcp.tools import get_subscription as _get_subscription
    return _get_subscription(subscription_id=subscription_id, customer_id=customer_id)


@tool
def update_subscription(subscription_id: str, action: str) -> dict:
    """Modify a subscription: pause, cancel, or resume."""
    from ecommerce.mcp.tools import update_subscription as _update_subscription
    return _update_subscription(subscription_id=subscription_id, action=action)


@tool
def create_support_ticket(customer_id: str, priority: str, category: str, summary: str, order_id: str = "") -> dict:
    """Escalate to a human agent by creating a support ticket."""
    from ecommerce.mcp.tools import create_support_ticket as _create_support_ticket
    return _create_support_ticket(
        customer_id=customer_id,
        priority=priority,
        category=category,
        summary=summary,
        order_id=order_id,
    )


# Default ecommerce tools for the account agent
ACCOUNT_ECOMMERCE_TOOLS = [
    get_customer,
    get_subscription,
    update_subscription,
    create_support_ticket,
]


def _get_llm():
    s = get_settings()
    return ChatOpenAI(model=s.compass_model, api_key=s.compass_api_key, base_url=s.compass_base_url, temperature=0.1)


def build_account_agent(mcp_tools: list | None = None):
    """Build account agent as a ReAct agent with MCP tools + memory tools."""
    tools = [memory_read, memory_write]
    if mcp_tools is not None:
        tools.extend(mcp_tools)
    else:
        tools.extend(ACCOUNT_ECOMMERCE_TOOLS)

    prompt = _PROMPT_PATH.read_text(encoding="utf-8")

    agent = create_react_agent(
        model=_get_llm(),
        tools=tools,
        prompt=prompt,
    )
    return agent


def run_account_agent(state: SupervisorState, mcp_tools: list | None = None) -> dict:
    """Run the account agent and return resolution."""
    agent = build_account_agent(mcp_tools)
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
        else "I couldn't help with your account question."
    )

    return {
        "routed_to": "account_agent",
        "resolution": {"action": "account_handled", "message": response_text},
        "messages": [AIMessage(content=response_text)],
    }
