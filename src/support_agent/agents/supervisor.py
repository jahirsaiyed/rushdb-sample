"""Supervisor Agent — routes customer messages to specialist sub-agents."""

from pathlib import Path

from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph

from support_agent.agents.memory_agent import load_memory_context
from support_agent.agents.state import SupervisorState
from support_agent.config import settings

_PROMPT_PATH = Path(__file__).parent / "prompts" / "supervisor.md"
_SYSTEM_PROMPT = _PROMPT_PATH.read_text(encoding="utf-8")


def _get_llm():
    return ChatOpenAI(
        model="gpt-4o",
        api_key=settings.openai_api_key,
        temperature=0.1,
    )


def load_memory(state: SupervisorState) -> dict:
    """Load customer memory context from RushDB."""
    customer_id = state.get("customer_id", "")
    if not customer_id:
        return {"memory_context": {}}
    ctx = load_memory_context(customer_id)
    return {"memory_context": {
        "customer": {"trust_score": ctx.customer.trust_score, "lifecycle_stage": ctx.customer.lifecycle_stage, "churn_risk": ctx.customer.churn_risk},
        "preferences": {"tone": ctx.preferences.tone, "verbosity": ctx.preferences.verbosity, "language": ctx.preferences.language},
        "sentiment": {"current": ctx.sentiment.current, "trend": ctx.sentiment.trend, "micro_frustrations": ctx.sentiment.micro_frustrations},
        "prompt_str": ctx.to_prompt_str(),
    }}


def classify_intent(state: SupervisorState) -> dict:
    """Classify the customer's intent using the LLM."""
    llm = _get_llm()
    messages = state.get("messages", [])
    if not messages:
        return {"intent": "unknown"}

    last_message = messages[-1].content if hasattr(messages[-1], "content") else str(messages[-1])
    memory_str = state.get("memory_context", {}).get("prompt_str", "No memory available")

    response = llm.invoke([
        {"role": "system", "content": f"Classify this customer message into exactly one intent: order, returns, product, account, escalate.\n\nCustomer Memory:\n{memory_str}\n\nRespond with ONLY the intent word."},
        {"role": "user", "content": last_message},
    ])
    intent = response.content.strip().lower()
    valid_intents = {"order", "returns", "product", "account", "escalate"}
    if intent not in valid_intents:
        intent = "order"
    return {"intent": intent}


def route_to_agent(state: SupervisorState) -> str:
    """Route to the appropriate sub-agent based on classified intent."""
    intent = state.get("intent", "order")
    routing = {
        "order": "order_agent",
        "returns": "returns_agent",
        "product": "product_agent",
        "account": "account_agent",
        "escalate": "synthesize",
    }
    return routing.get(intent, "order_agent")


def order_agent_node(state: SupervisorState) -> dict:
    """Placeholder — replaced when sub-agents are built in Task 8."""
    return {"routed_to": "order_agent", "resolution": {"action": "stub", "message": "Order agent placeholder"}}


def returns_agent_node(state: SupervisorState) -> dict:
    """Placeholder — replaced when sub-agents are built in Task 8."""
    return {"routed_to": "returns_agent", "resolution": {"action": "stub", "message": "Returns agent placeholder"}}


def product_agent_node(state: SupervisorState) -> dict:
    """Placeholder — replaced when sub-agents are built in Task 9."""
    return {"routed_to": "product_agent", "resolution": {"action": "stub", "message": "Product agent placeholder"}}


def account_agent_node(state: SupervisorState) -> dict:
    """Placeholder — replaced when sub-agents are built in Task 9."""
    return {"routed_to": "account_agent", "resolution": {"action": "stub", "message": "Account agent placeholder"}}


def synthesize_response(state: SupervisorState) -> dict:
    """Synthesize the final customer-facing response."""
    llm = _get_llm()
    memory_ctx = state.get("memory_context", {})
    prefs = memory_ctx.get("preferences", {})
    tone = prefs.get("tone", "neutral")
    verbosity = prefs.get("verbosity", "normal")
    resolution = state.get("resolution", {})
    messages = state.get("messages", [])

    prompt = _SYSTEM_PROMPT.replace("{memory_context}", memory_ctx.get("prompt_str", "")).replace("{tone}", tone).replace("{verbosity}", verbosity).replace("{language}", prefs.get("language", "en"))

    synth_messages = [
        {"role": "system", "content": prompt},
        {"role": "system", "content": f"Resolution from {state.get('routed_to', 'agent')}: {resolution}"},
    ]
    for msg in messages:
        role = msg.type if hasattr(msg, "type") else "user"
        content = msg.content if hasattr(msg, "content") else str(msg)
        synth_messages.append({"role": role, "content": content})

    response = llm.invoke(synth_messages)
    from langchain_core.messages import AIMessage
    return {"messages": [AIMessage(content=response.content)]}


def build_supervisor_graph():
    """Build and compile the supervisor StateGraph."""
    graph = StateGraph(SupervisorState)

    graph.add_node("load_memory", load_memory)
    graph.add_node("classify_intent", classify_intent)
    graph.add_node("order_agent", order_agent_node)
    graph.add_node("returns_agent", returns_agent_node)
    graph.add_node("product_agent", product_agent_node)
    graph.add_node("account_agent", account_agent_node)
    graph.add_node("synthesize", synthesize_response)

    graph.set_entry_point("load_memory")
    graph.add_edge("load_memory", "classify_intent")
    graph.add_conditional_edges("classify_intent", route_to_agent)
    graph.add_edge("order_agent", "synthesize")
    graph.add_edge("returns_agent", "synthesize")
    graph.add_edge("product_agent", "synthesize")
    graph.add_edge("account_agent", "synthesize")
    graph.add_edge("synthesize", END)

    return graph.compile()
