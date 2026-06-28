"""Product sub-agent — handles product questions, search, and recommendations."""

import sys
from pathlib import Path

from langchain_core.messages import AIMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from support_agent.agents.memory_agent import memory_read, memory_write
from support_agent.agents.state import SupervisorState
from support_agent.config import get_settings

_PROMPT_PATH = Path(__file__).parent / "prompts" / "product.md"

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
def search_products(query: str = "", category: str = "", type: str = "", max_price: float = 0) -> list:
    """Search product catalog by query, category, type, or price."""
    from ecommerce.mcp.tools import search_products as _search_products
    return _search_products(query=query, category=category, type=type, max_price=max_price)


@tool
def get_product(product_id: str) -> dict:
    """Get detailed product information."""
    from ecommerce.mcp.tools import get_product as _get_product
    return _get_product(product_id=product_id)


@tool
def check_stock(product_id: str) -> dict:
    """Check product availability and stock level."""
    from ecommerce.mcp.tools import check_stock as _check_stock
    return _check_stock(product_id=product_id)


# Default ecommerce tools for the product agent
PRODUCT_ECOMMERCE_TOOLS = [
    search_products,
    get_product,
    check_stock,
]


def _get_llm():
    s = get_settings()
    return ChatOpenAI(model=s.compass_model, api_key=s.compass_api_key, base_url=s.compass_base_url, temperature=0.3)


def build_product_agent(mcp_tools: list | None = None):
    """Build product agent as a ReAct agent with MCP tools + memory tools."""
    tools = [memory_read, memory_write]
    if mcp_tools is not None:
        tools.extend(mcp_tools)
    else:
        tools.extend(PRODUCT_ECOMMERCE_TOOLS)

    prompt = _PROMPT_PATH.read_text(encoding="utf-8")

    agent = create_react_agent(
        model=_get_llm(),
        tools=tools,
        prompt=prompt,
    )
    return agent


def run_product_agent(state: SupervisorState, mcp_tools: list | None = None) -> dict:
    """Run the product agent and return resolution."""
    agent = build_product_agent(mcp_tools)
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
        else "I couldn't help with your product question."
    )

    return {
        "routed_to": "product_agent",
        "resolution": {"action": "product_handled", "message": response_text},
        "messages": [AIMessage(content=response_text)],
    }
