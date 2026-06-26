"""Memory Agent — internal agent for RushDB read/write operations."""

from langchain_core.tools import tool

from support_agent.memory import MemoryClient, MemoryContext, build_memory_context

_client: MemoryClient | None = None


def _get_client() -> MemoryClient:
    global _client
    if _client is None:
        _client = MemoryClient()
    return _client


def set_client(client: MemoryClient) -> None:
    """Override the memory client (for testing)."""
    global _client
    _client = client


@tool
def memory_read(customer_id: str) -> str:
    """Load full customer memory context from RushDB. Returns a formatted string
    with trust score, preferences, sentiment, recent issues, effective resolutions,
    and self-corrections. Use this at the start of every conversation."""
    client = _get_client()
    ctx = build_memory_context(client, customer_id)
    return ctx.to_prompt_str()


@tool
def memory_write(customer_id: str, label: str, data: str) -> str:
    """Write a record to the customer's memory graph in RushDB.

    Args:
        customer_id: The customer's ID
        label: Record type (e.g., SENTIMENT, PREFERENCE, SELF_CORRECTION, ISSUE, RESOLUTION)
        data: JSON string of the record data
    """
    import json

    client = _get_client()
    try:
        record_data = json.loads(data)
    except json.JSONDecodeError:
        return "Error: data must be valid JSON"

    record_data["customer_id"] = customer_id

    merge_fields = ["customer_id"]
    if label in ("PREFERENCE", "CUSTOMER"):
        result = client.upsert_record(label, record_data, merge_by=merge_fields)
    else:
        result = client.create_record(label, record_data)

    if "error" in result:
        return f"Error writing memory: {result['error']}"
    return f"Memory record created: {label} for {customer_id}"


def load_memory_context(customer_id: str) -> MemoryContext:
    """Direct Python call to load memory context (not a tool)."""
    client = _get_client()
    return build_memory_context(client, customer_id)
