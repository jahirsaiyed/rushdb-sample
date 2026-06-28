"""Supervisor Agent — routes customer messages to specialist sub-agents."""

from pathlib import Path

from langchain_core.messages import AIMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph

from support_agent.agents.memory_agent import load_memory_context
from support_agent.agents.state import SupervisorState
from support_agent.config import get_settings

_PROMPT_PATH = Path(__file__).parent / "prompts" / "supervisor.md"
_SYSTEM_PROMPT = _PROMPT_PATH.read_text(encoding="utf-8")


def _has_llm() -> bool:
    return bool(get_settings().compass_api_key)


def _get_llm():
    s = get_settings()
    return ChatOpenAI(
        model=s.compass_model,
        api_key=s.compass_api_key,
        base_url=s.compass_base_url,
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


def _classify_by_keywords(text: str) -> str:
    """Fallback keyword-based classifier when no LLM is available."""
    text_lower = text.lower()
    if any(w in text_lower for w in ("return", "refund", "exchange", "send back")):
        return "returns"
    if any(w in text_lower for w in ("product", "item", "stock", "catalog", "recommend", "search")):
        return "product"
    if any(w in text_lower for w in ("account", "profile", "subscription", "password", "email", "settings")):
        return "account"
    if any(w in text_lower for w in ("order", "shipping", "delivery", "track", "where is", "status", "cancel")):
        return "order"
    return "order"


def classify_intent(state: SupervisorState) -> dict:
    """Classify the customer's intent using the LLM (or keywords as fallback)."""
    messages = state.get("messages", [])
    if not messages:
        return {"intent": "unknown"}

    last_message = messages[-1].content if hasattr(messages[-1], "content") else str(messages[-1])

    if not _has_llm():
        return {"intent": _classify_by_keywords(last_message)}

    llm = _get_llm()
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


def _fallback_response(agent_name: str, state: SupervisorState) -> dict:
    """Return a helpful message when the sub-agent can't run (no LLM key)."""
    user_msg = ""
    for m in reversed(state.get("messages", [])):
        if hasattr(m, "type") and m.type == "human":
            user_msg = m.content
            break
        elif hasattr(m, "content"):
            user_msg = m.content
            break
    return {
        "messages": [AIMessage(
            content=f"[{agent_name} agent] I received your message: \"{user_msg}\". "
                    f"To get a full AI-powered response, set COMPASS_API_KEY in .env. "
                    f"The system classified your intent as '{state.get('intent', 'unknown')}' "
                    f"and would route to the {agent_name} specialist."
        )],
        "routed_to": agent_name,
    }


def order_agent_node(state: SupervisorState) -> dict:
    """Delegate to the order sub-agent."""
    if not _has_llm():
        return _fallback_response("order", state)
    from support_agent.agents.order_agent import run_order_agent
    return run_order_agent(state)


def returns_agent_node(state: SupervisorState) -> dict:
    """Delegate to the returns sub-agent."""
    if not _has_llm():
        return _fallback_response("returns", state)
    from support_agent.agents.returns_agent import run_returns_agent
    return run_returns_agent(state)


def product_agent_node(state: SupervisorState) -> dict:
    """Delegate to the product sub-agent."""
    if not _has_llm():
        return _fallback_response("product", state)
    from support_agent.agents.product_agent import run_product_agent
    return run_product_agent(state)


def account_agent_node(state: SupervisorState) -> dict:
    """Delegate to the account sub-agent."""
    if not _has_llm():
        return _fallback_response("account", state)
    from support_agent.agents.account_agent import run_account_agent
    return run_account_agent(state)


def synthesize_response(state: SupervisorState) -> dict:
    """Synthesize the final customer-facing response."""
    memory_ctx = state.get("memory_context", {})
    prefs = memory_ctx.get("preferences", {})
    tone = prefs.get("tone", "neutral")
    verbosity = prefs.get("verbosity", "normal")
    resolution = state.get("resolution", {})
    messages = state.get("messages", [])

    if not _has_llm():
        # Fallback: echo the sub-agent result or a default message
        ai_msgs = [m for m in messages if hasattr(m, "type") and m.type == "ai"]
        if ai_msgs:
            return {"messages": [AIMessage(content=ai_msgs[-1].content)]}
        routed = state.get("routed_to", "support")
        return {"messages": [AIMessage(
            content=f"I've routed your request to the {routed} team. "
                    f"To get a full AI response, please set COMPASS_API_KEY in your .env file."
        )]}

    llm = _get_llm()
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
