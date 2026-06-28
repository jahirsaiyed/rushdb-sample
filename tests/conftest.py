"""Pytest configuration: set required env vars before any module imports."""

import os

# Set required env vars before pydantic-settings tries to validate them.
# These are dummy values used only for unit tests — no live services are contacted.
os.environ.setdefault("COMPASS_API_KEY", "test-compass-dummy")
os.environ.setdefault("RUSHDB_API_TOKEN", "test-token-dummy")
os.environ.setdefault("RUSHDB_URL", "https://api.rushdb.com")
os.environ.setdefault("SUPABASE_URL", "https://test.supabase.co")
os.environ.setdefault("SUPABASE_KEY", "test-supabase-key")

import pytest
from unittest.mock import patch
from datetime import datetime, timezone


class InMemoryConversationStore:
    """Drop-in replacement for conversation_store that keeps data in a dict."""

    def __init__(self):
        self._data: dict[str, dict] = {}

    def create_conversation(self, conv_id: str, customer_id: str, channel: str) -> dict:
        row = {
            "conversation_id": conv_id,
            "customer_id": customer_id,
            "channel": channel,
            "messages": [],
            "started_at": datetime.now(timezone.utc).isoformat(),
            "active": True,
        }
        self._data[conv_id] = row
        return row

    def get_conversation(self, conv_id: str) -> dict | None:
        return self._data.get(conv_id)

    def list_conversations(self, customer_id: str | None = None) -> list[dict]:
        results = list(self._data.values())
        if customer_id:
            results = [r for r in results if r["customer_id"] == customer_id]
        return results

    def append_message(self, conv_id: str, role: str, content: str) -> None:
        session = self._data.get(conv_id)
        if session:
            session["messages"].append({"role": role, "content": content})

    def set_feedback(self, conv_id: str, score: float, comment: str) -> None:
        session = self._data.get(conv_id)
        if session:
            session["csat_score"] = score
            session["feedback_comment"] = comment

    def set_inactive(self, conv_id: str) -> None:
        session = self._data.get(conv_id)
        if session:
            session["active"] = False


@pytest.fixture(autouse=True)
def mock_conversation_store():
    """Replace Supabase-backed store with in-memory version for all tests."""
    mem_store = InMemoryConversationStore()
    with patch("support_agent.api.conversations.store", mem_store), \
         patch("support_agent.api.websocket.store", mem_store):
        yield mem_store
