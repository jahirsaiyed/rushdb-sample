from unittest.mock import MagicMock

from support_agent.memory.client import MemoryClient
from support_agent.memory.schemas import MemoryContext
from support_agent.agents.memory_agent import (
    load_memory_context,
    memory_read,
    memory_write,
    set_client,
)


def _mock_client() -> MemoryClient:
    client = MagicMock(spec=MemoryClient)
    client.find_records.return_value = []
    client.find_related.return_value = []
    client.create_record.return_value = {"id": "rec_001", "label": "TEST"}
    client.upsert_record.return_value = {"id": "rec_001", "label": "TEST"}
    return client


def test_load_memory_context_returns_context():
    set_client(_mock_client())
    ctx = load_memory_context("cust_001")
    assert isinstance(ctx, MemoryContext)
    assert ctx.customer_id == "cust_001"


def test_memory_read_tool_returns_string():
    set_client(_mock_client())
    result = memory_read.invoke({"customer_id": "cust_001"})
    assert "cust_001" in result
    assert "Trust Score" in result


def test_memory_write_tool_creates_record():
    client = _mock_client()
    set_client(client)
    result = memory_write.invoke({
        "customer_id": "cust_001",
        "label": "SENTIMENT",
        "data": '{"score": 0.8, "trend": "improving"}',
    })
    assert "Memory record created" in result
    client.create_record.assert_called_once()


def test_memory_write_tool_upserts_preference():
    client = _mock_client()
    set_client(client)
    result = memory_write.invoke({
        "customer_id": "cust_001",
        "label": "PREFERENCE",
        "data": '{"tone": "casual"}',
    })
    assert "Memory record created" in result
    client.upsert_record.assert_called_once()


def test_memory_write_tool_invalid_json():
    set_client(_mock_client())
    result = memory_write.invoke({
        "customer_id": "cust_001",
        "label": "TEST",
        "data": "not json",
    })
    assert "Error" in result
