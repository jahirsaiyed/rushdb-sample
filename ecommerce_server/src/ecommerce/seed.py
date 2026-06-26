"""Seed the ecommerce database with realistic sample data."""

from datetime import datetime, timedelta
from uuid import uuid4

from sqlalchemy import Engine
from sqlalchemy.orm import Session

from ecommerce.db import Base
from ecommerce.models import (
    Address, Customer, Order, OrderItem, Product, Return, Shipment, Subscription,
)


def _id() -> str:
    return uuid4().hex[:12]


def seed_database(engine: Engine) -> None:
    Base.metadata.create_all(engine)

    with Session(engine) as s:
        if s.query(Customer).count() > 0:
            return

        now = datetime.utcnow()

        # --- 10 Customers (3 standard, 4 premium, 3 vip) ---
        customers = []
        tiers = (["standard"] * 3) + (["premium"] * 4) + (["vip"] * 3)
        names = [
            "Alice Martin", "Bob Chen", "Carol Davis", "Dan Wilson",
            "Eve Thompson", "Frank Garcia", "Grace Lee", "Hank Brown",
            "Iris Patel", "Jack Kim",
        ]
        for i, (name, tier) in enumerate(zip(names, tiers)):
            first = name.split()[0].lower()
            c = Customer(
                id=f"cust_{i+1:03d}",
                name=name,
                email=f"{first}@example.com",
                phone=f"+1555000{i:04d}",
                tier=tier,
                created_at=now - timedelta(days=365 - i * 30),
            )
            customers.append(c)
            s.add(c)

            addr = Address(
                id=f"addr_{i+1:03d}",
                customer_id=c.id,
                type="shipping",
                street=f"{100 + i} Main St",
                city="Springfield",
                state="IL",
                zip="62701",
                country="US",
                is_default=True,
            )
            s.add(addr)

        # --- 30 Products ---
        products = []
        product_data = [
            # Electronics (8)
            ("Wireless Headphones", "electronics", "physical", 79.99, 150),
            ("USB-C Hub", "electronics", "physical", 49.99, 200),
            ("Mechanical Keyboard", "electronics", "physical", 129.99, 80),
            ("Webcam HD", "electronics", "physical", 69.99, 120),
            ("Portable Monitor", "electronics", "physical", 249.99, 40),
            ("Bluetooth Speaker", "electronics", "physical", 39.99, 300),
            ("Smart Watch", "electronics", "physical", 199.99, 60),
            ("Wireless Mouse", "electronics", "physical", 29.99, 250),
            # Clothing (8)
            ("Cotton T-Shirt", "clothing", "physical", 24.99, 500),
            ("Denim Jacket", "clothing", "physical", 89.99, 100),
            ("Running Shoes", "clothing", "physical", 119.99, 150),
            ("Wool Sweater", "clothing", "physical", 69.99, 80),
            ("Cargo Pants", "clothing", "physical", 54.99, 200),
            ("Baseball Cap", "clothing", "physical", 19.99, 400),
            ("Winter Boots", "clothing", "physical", 149.99, 60),
            ("Silk Scarf", "clothing", "physical", 34.99, 180),
            # Digital (7)
            ("Cloud Storage Pro", "digital", "digital", 9.99, 9999),
            ("Photo Editor Suite", "digital", "digital", 14.99, 9999),
            ("VPN Annual", "digital", "digital", 59.99, 9999),
            ("Music Streaming", "digital", "digital", 9.99, 9999),
            ("Online Course: Python", "digital", "digital", 49.99, 9999),
            ("E-Book Bundle", "digital", "digital", 29.99, 9999),
            ("Fitness App Premium", "digital", "digital", 7.99, 9999),
            # Home (7)
            ("Desk Lamp", "home", "physical", 44.99, 200),
            ("Ergonomic Chair", "home", "physical", 349.99, 30),
            ("Standing Desk Mat", "home", "physical", 39.99, 150),
            ("Plant Pot Set", "home", "physical", 24.99, 300),
            ("Wall Shelf", "home", "physical", 59.99, 100),
            ("Desk Organizer", "home", "physical", 19.99, 250),
            ("LED Strip Lights", "home", "physical", 14.99, 400),
        ]
        for i, (name, cat, typ, price, stock) in enumerate(product_data):
            p = Product(
                id=f"prod_{i+1:03d}",
                name=name,
                description=f"High-quality {name.lower()} for everyday use.",
                category=cat,
                type=typ,
                price=price,
                stock=stock,
            )
            products.append(p)
            s.add(p)

        # --- 55 Orders ---
        statuses = ["pending", "confirmed", "processing", "shipped", "delivered", "cancelled"]
        order_count = 0
        for ci, cust in enumerate(customers):
            n_orders = 4 + (ci % 4)  # 4-7 orders per customer
            for oi in range(n_orders):
                order_count += 1
                days_ago = 300 - (ci * 20) - (oi * 15)
                status = statuses[min(oi, len(statuses) - 1)]
                # VIP customers: mostly delivered
                if cust.tier == "vip" and oi < n_orders - 1:
                    status = "delivered"
                # Alice (cust_001) demo: first 3 orders are shipped (for exception shipments)
                if cust.id == "cust_001" and oi < 3:
                    status = "shipped"
                is_gift = (ci == 7 and oi == 0)  # Hank's first order is a gift
                prod = products[(ci * 3 + oi) % len(products)]
                qty = 1 + (oi % 3)
                total = round(prod.price * qty, 2)

                order = Order(
                    id=f"ord_{order_count:03d}",
                    customer_id=cust.id,
                    status=status,
                    total=total,
                    shipping_address_id=f"addr_{ci+1:03d}",
                    is_gift=is_gift,
                    gift_message="Happy Birthday!" if is_gift else None,
                    created_at=now - timedelta(days=max(days_ago, 1)),
                    updated_at=now - timedelta(days=max(days_ago - 3, 0)),
                )
                s.add(order)

                item = OrderItem(
                    id=f"item_{order_count:03d}",
                    order_id=order.id,
                    product_id=prod.id,
                    quantity=qty,
                    unit_price=prod.price,
                )
                s.add(item)

                # Shipments for shipped/delivered orders
                if status in ("shipped", "delivered"):
                    ship_status = "delivered" if status == "delivered" else "in_transit"
                    # Demo: cust_001 (Alice) gets 3 late/exception shipments
                    if cust.id == "cust_001" and oi < 3:
                        ship_status = "exception"
                    shipment = Shipment(
                        id=f"ship_{order_count:03d}",
                        order_id=order.id,
                        carrier=["ups", "fedex", "usps"][order_count % 3],
                        tracking_number=f"TRK{order_count:08d}",
                        status=ship_status,
                        estimated_delivery=(now - timedelta(days=max(days_ago - 7, 0))).strftime("%Y-%m-%d"),
                        actual_delivery=(
                            (now - timedelta(days=max(days_ago - 5, 0))).strftime("%Y-%m-%d")
                            if ship_status == "delivered" else None
                        ),
                        last_location="Distribution Center" if ship_status != "delivered" else "Delivered",
                    )
                    s.add(shipment)

        # --- Returns ---
        return_data = [
            ("ord_003", "cust_001", "defective", "refunded", 79.99, "original_payment"),
            ("ord_010", "cust_002", "wrong_item", "approved", 49.99, "store_credit"),
            ("ord_015", "cust_003", "changed_mind", "requested", None, None),
            ("ord_022", "cust_004", "not_as_described", "shipped_back", 89.99, "original_payment"),
            ("ord_030", "cust_005", "too_late", "received", 24.99, "store_credit"),
            ("ord_035", "cust_006", "defective", "refunded", 129.99, "original_payment"),
            ("ord_042", "cust_007", "changed_mind", "requested", None, None),
        ]
        for i, (oid, cid, reason, status, amount, method) in enumerate(return_data):
            ret = Return(
                id=f"ret_{i+1:03d}",
                order_id=oid,
                customer_id=cid,
                reason=reason,
                status=status,
                refund_amount=amount,
                refund_method=method,
                created_at=now - timedelta(days=30 - i * 3),
            )
            s.add(ret)

        # --- Subscriptions (digital products) ---
        sub_data = [
            ("cust_001", "prod_017", "monthly", "active"),
            ("cust_003", "prod_020", "annual", "active"),
            ("cust_005", "prod_019", "annual", "active"),
            ("cust_008", "prod_023", "monthly", "paused"),
            ("cust_010", "prod_017", "monthly", "cancelled"),
        ]
        for i, (cid, pid, plan, status) in enumerate(sub_data):
            sub = Subscription(
                id=f"sub_{i+1:03d}",
                customer_id=cid,
                product_id=pid,
                plan=plan,
                status=status,
                current_period_start=(now - timedelta(days=15)).strftime("%Y-%m-%d"),
                current_period_end=(now + timedelta(days=15)).strftime("%Y-%m-%d"),
                auto_renew=status == "active",
            )
            s.add(sub)

        s.commit()


if __name__ == "__main__":
    from ecommerce.db import get_engine
    engine = get_engine("ecommerce.db")
    seed_database(engine)
    print("Database seeded successfully.")
