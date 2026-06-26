import pytest
from sqlalchemy import create_engine

from ecommerce.db import Base
from ecommerce.mcp import tools
from ecommerce.seed import seed_database


@pytest.fixture(scope="module", autouse=True)
def setup_db():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    seed_database(engine)
    tools._engine = engine


def test_get_customer_by_id():
    result = tools.get_customer(customer_id="cust_001")
    assert result["name"] == "Alice Martin"


def test_get_customer_by_email():
    result = tools.get_customer(email="alice@example.com")
    assert result["id"] == "cust_001"


def test_get_customer_not_found():
    result = tools.get_customer(customer_id="nonexistent")
    assert "error" in result


def test_get_customer_orders():
    orders = tools.get_customer_orders("cust_001")
    assert len(orders) >= 1
    assert "items" in orders[0]


def test_get_order():
    result = tools.get_order("ord_001")
    assert result["customer_id"] == "cust_001"


def test_search_products_by_category():
    results = tools.search_products(category="electronics")
    assert len(results) == 8


def test_check_stock():
    result = tools.check_stock("prod_001")
    assert result["available"] is True


def test_get_shipment_by_order():
    result = tools.get_shipment(order_id="ord_001")
    assert isinstance(result, list)


def test_get_customer_returns():
    returns = tools.get_customer_returns("cust_001")
    assert len(returns) >= 1


def test_create_return():
    result = tools.create_return("ord_005", "defective")
    assert result["ok"] is True
    assert result["status"] == "requested"


def test_get_subscription_by_customer():
    result = tools.get_subscription(customer_id="cust_001")
    assert isinstance(result, list)
    assert len(result) >= 1


def test_update_subscription_pause():
    subs = tools.get_subscription(customer_id="cust_001")
    sub_id = subs[0]["id"]
    result = tools.update_subscription(sub_id, "pause")
    assert result["ok"] is True
    assert result["status"] == "paused"


def test_create_support_ticket():
    result = tools.create_support_ticket("cust_001", "high", "order_issue", "Order never arrived")
    assert result["ok"] is True
    assert result["status"] == "open"


def test_apply_discount():
    result = tools.apply_discount("cust_001", 10.0, "loyalty", "one_time")
    assert result["ok"] is True
