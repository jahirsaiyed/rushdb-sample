import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

from support_agent.main import app
from support_agent.api.auth import create_token


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def auth_header():
    token = create_token("cust_001", role="customer")
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_header():
    token = create_token("admin_001", role="admin")
    return {"Authorization": f"Bearer {token}"}


def test_health(client):
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_start_conversation_no_auth(client):
    r = client.post("/api/v1/conversations/", json={"customer_id": "cust_001"})
    assert r.status_code == 401


def test_start_conversation(client, auth_header):
    r = client.post(
        "/api/v1/conversations/",
        json={"customer_id": "cust_001", "channel": "rest"},
        headers=auth_header,
    )
    assert r.status_code == 200
    data = r.json()
    assert data["customer_id"] == "cust_001"
    assert "conversation_id" in data


def test_get_conversation_not_found(client, auth_header):
    r = client.get("/api/v1/conversations/nonexistent", headers=auth_header)
    assert r.status_code == 404


def test_customer_memory_requires_admin(client, auth_header):
    r = client.get("/api/v1/customers/cust_001/memory", headers=auth_header)
    assert r.status_code == 403


def test_send_message_invokes_graph(client, auth_header):
    """Test that sending a message calls the supervisor graph (mocked)."""
    # Start a conversation first
    r = client.post(
        "/api/v1/conversations/",
        json={"customer_id": "cust_001", "channel": "rest"},
        headers=auth_header,
    )
    assert r.status_code == 200
    conv_id = r.json()["conversation_id"]

    mock_result = {
        "messages": [MagicMock(type="ai", content="Hello! How can I help?")],
        "routed_to": "order_agent",
        "intent": "order",
    }

    with patch("support_agent.api.conversations._get_supervisor") as mock_sup:
        mock_graph = MagicMock()
        mock_graph.invoke.return_value = mock_result
        mock_sup.return_value = mock_graph

        r = client.post(
            f"/api/v1/conversations/{conv_id}/messages",
            json={"content": "Where is my order?"},
            headers=auth_header,
        )
        assert r.status_code == 200
        data = r.json()
        assert "message_id" in data
        assert data["content"] == "Hello! How can I help?"
        assert data["agent"] == "order_agent"


def test_send_message_conversation_not_found(client, auth_header):
    r = client.post(
        "/api/v1/conversations/doesnotexist/messages",
        json={"content": "Hello"},
        headers=auth_header,
    )
    assert r.status_code == 404


def test_get_conversation_after_start(client, auth_header):
    r = client.post(
        "/api/v1/conversations/",
        json={"customer_id": "cust_002", "channel": "rest"},
        headers=auth_header,
    )
    assert r.status_code == 200
    conv_id = r.json()["conversation_id"]

    r = client.get(f"/api/v1/conversations/{conv_id}", headers=auth_header)
    assert r.status_code == 200
    data = r.json()
    assert data["conversation_id"] == conv_id
    assert data["customer_id"] == "cust_002"
    assert data["messages"] == []


def test_submit_feedback(client, auth_header):
    r = client.post(
        "/api/v1/conversations/",
        json={"customer_id": "cust_003", "channel": "rest"},
        headers=auth_header,
    )
    conv_id = r.json()["conversation_id"]

    r = client.post(
        f"/api/v1/conversations/{conv_id}/feedback",
        json={"score": 4.5, "comment": "Great service!"},
        headers=auth_header,
    )
    assert r.status_code == 200
    assert r.json()["ok"] is True


def test_invalid_jwt(client):
    r = client.get(
        "/api/v1/conversations/test",
        headers={"Authorization": "Bearer invalid.token.here"},
    )
    assert r.status_code == 401


def test_missing_auth_header(client):
    r = client.get("/api/v1/conversations/test")
    assert r.status_code == 401


def test_admin_can_delete_memory(client, admin_header):
    """Test that admin can delete customer memory (mocked)."""
    with patch("support_agent.api.customers.MemoryClient") as MockClient:
        mock_instance = MockClient.return_value
        mock_instance.delete_customer_data.return_value = True

        r = client.delete("/api/v1/customers/cust_001/memory", headers=admin_header)
        assert r.status_code == 200
        assert r.json()["ok"] is True
        assert r.json()["action"] == "memory_erased"
