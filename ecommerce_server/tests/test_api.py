import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from ecommerce.db import Base, get_db
from ecommerce.main import app
from ecommerce.seed import seed_database


@pytest.fixture(scope="module")
def test_engine():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    seed_database(engine)
    return engine


@pytest.fixture(scope="module")
def client(test_engine):
    def override_get_db():
        with Session(test_engine) as s:
            yield s

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200


def test_get_customer(client):
    r = client.get("/api/customers/cust_001")
    assert r.status_code == 200
    assert r.json()["name"] == "Alice Martin"


def test_get_customer_not_found(client):
    r = client.get("/api/customers/nonexistent")
    assert r.status_code == 404


def test_get_customer_orders(client):
    r = client.get("/api/orders/customer/cust_001")
    assert r.status_code == 200
    assert len(r.json()) >= 1


def test_get_order_with_items(client):
    r = client.get("/api/orders/ord_001")
    assert r.status_code == 200
    data = r.json()
    assert "items" in data
    assert len(data["items"]) >= 1


def test_search_products(client):
    r = client.get("/api/products/", params={"category": "electronics"})
    assert r.status_code == 200
    assert len(r.json()) == 8


def test_search_products_by_query(client):
    r = client.get("/api/products/", params={"query": "Headphones"})
    assert r.status_code == 200
    assert len(r.json()) >= 1


def test_check_stock(client):
    r = client.get("/api/products/prod_001/stock")
    assert r.status_code == 200
    assert r.json()["available"] is True


def test_get_shipments(client):
    r = client.get("/api/shipping/order/ord_001")
    assert r.status_code == 200


def test_get_customer_returns(client):
    r = client.get("/api/returns/customer/cust_001")
    assert r.status_code == 200
    assert len(r.json()) >= 1


def test_create_return(client):
    r = client.post("/api/returns/", json={"order_id": "ord_005", "reason": "defective"})
    assert r.status_code == 200
    assert r.json()["status"] == "requested"


def test_cancel_order_delivered_guard(client):
    # Get an order and set its status to delivered
    r = client.put("/api/orders/ord_001/status", json={"status": "delivered"})
    assert r.status_code == 200
    # Try to cancel the delivered order - should fail with 400
    r = client.post("/api/orders/ord_001/cancel")
    assert r.status_code == 400
    assert "Cannot cancel order" in r.json()["detail"]
