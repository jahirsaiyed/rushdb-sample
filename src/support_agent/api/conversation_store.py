"""Conversation persistence using Supabase Postgres."""

from datetime import datetime, timezone

from supabase import create_client, Client

from support_agent.config import get_settings


def _get_client() -> Client:
    settings = get_settings()
    return create_client(settings.supabase_url, settings.supabase_key)


def create_conversation(conv_id: str, customer_id: str, channel: str) -> dict:
    client = _get_client()
    row = {
        "conversation_id": conv_id,
        "customer_id": customer_id,
        "channel": channel,
        "messages": [],
        "started_at": datetime.now(timezone.utc).isoformat(),
        "active": True,
    }
    client.table("conversations").insert(row).execute()
    return row


def get_conversation(conv_id: str) -> dict | None:
    client = _get_client()
    result = (
        client.table("conversations")
        .select("*")
        .eq("conversation_id", conv_id)
        .maybe_single()
        .execute()
    )
    return result.data


def list_conversations(customer_id: str | None = None) -> list[dict]:
    client = _get_client()
    query = client.table("conversations").select("*")
    if customer_id:
        query = query.eq("customer_id", customer_id)
    query = query.order("started_at", desc=True)
    result = query.execute()
    return result.data


def append_message(conv_id: str, role: str, content: str) -> None:
    session = get_conversation(conv_id)
    if not session:
        return
    messages = session.get("messages", [])
    messages.append({"role": role, "content": content})
    client = _get_client()
    (
        client.table("conversations")
        .update({"messages": messages})
        .eq("conversation_id", conv_id)
        .execute()
    )


def set_feedback(conv_id: str, score: float, comment: str) -> None:
    client = _get_client()
    (
        client.table("conversations")
        .update({"csat_score": score, "feedback_comment": comment})
        .eq("conversation_id", conv_id)
        .execute()
    )


def set_inactive(conv_id: str) -> None:
    client = _get_client()
    (
        client.table("conversations")
        .update({"active": False})
        .eq("conversation_id", conv_id)
        .execute()
    )
