import json
import pytest
from fastapi.testclient import TestClient

from support_agent.main import app
from support_agent.api.auth import create_token


@pytest.fixture
def client():
    return TestClient(app)


def test_websocket_rejects_invalid_token(client):
    with pytest.raises(Exception):
        with client.websocket_connect("/ws/v1/conversations/test?token=invalid"):
            pass


def test_websocket_rejects_missing_token(client):
    with pytest.raises(Exception):
        with client.websocket_connect("/ws/v1/conversations/test"):
            pass


def test_websocket_accepts_valid_token(client):
    """Test that a valid JWT token allows WebSocket connection."""
    token = create_token("cust_001", role="customer")
    with client.websocket_connect(f"/ws/v1/conversations/ws_test_conv?token={token}") as ws:
        # Connection accepted — send a non-message type to avoid invoking the graph
        ws.send_json({"type": "ping"})
        # No response expected for unknown types; connection stays open
