import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from ecommerce.db import Base, get_engine
from ecommerce.models import Customer, Product, Order, OrderItem, Shipment, Return, Subscription
from ecommerce.seed import seed_database


@pytest.fixture
def engine():
    eng = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(eng)
    return eng


@pytest.fixture
def session(engine):
    with Session(engine) as s:
        yield s


def test_seed_creates_customers(engine, session):
    seed_database(engine)
    customers = session.query(Customer).all()
    assert len(customers) == 10


def test_seed_creates_products(engine, session):
    seed_database(engine)
    products = session.query(Product).all()
    assert len(products) == 30


def test_seed_creates_orders_with_items(engine, session):
    seed_database(engine)
    orders = session.query(Order).all()
    assert len(orders) >= 50
    items = session.query(OrderItem).all()
    assert len(items) >= 50


def test_seed_creates_shipments(engine, session):
    seed_database(engine)
    shipments = session.query(Shipment).all()
    assert len(shipments) >= 10


def test_seed_creates_returns(engine, session):
    seed_database(engine)
    returns = session.query(Return).all()
    assert len(returns) >= 5


def test_seed_creates_demo_scenarios(engine, session):
    """Verify deliberately problematic data exists for demos."""
    seed_database(engine)
    # Customer with 3+ late deliveries
    late_shipments = (
        session.query(Shipment)
        .filter(Shipment.status == "exception")
        .all()
    )
    assert len(late_shipments) >= 3

    # VIP customer exists
    vips = session.query(Customer).filter(Customer.tier == "vip").all()
    assert len(vips) >= 1

    # Gift orders exist
    gifts = session.query(Order).filter(Order.is_gift.is_(True)).all()
    assert len(gifts) >= 1
