"""MCP tool definitions for the ecommerce server."""

from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, joinedload

from ecommerce.db import Base
from ecommerce.models import (
    Customer, Order, OrderItem, Product, Shipment, Return, Subscription, SupportTicket,
)

_engine = None


def _get_engine():
    global _engine
    if _engine is None:
        _engine = create_engine("sqlite:///ecommerce.db")
        Base.metadata.create_all(_engine)
    return _engine


def _session():
    return Session(_get_engine())


def get_customer(customer_id: str = "", email: str = "") -> dict:
    """Look up a customer by ID or email."""
    with _session() as s:
        if customer_id:
            c = s.query(Customer).filter(Customer.id == customer_id).first()
        elif email:
            c = s.query(Customer).filter(Customer.email == email).first()
        else:
            return {"error": "Provide customer_id or email"}
        if not c:
            return {"error": "Customer not found"}
        return {"id": c.id, "name": c.name, "email": c.email, "phone": c.phone, "tier": c.tier}


def get_customer_orders(customer_id: str, status: str = "", limit: int = 20) -> list[dict]:
    """List all orders for a customer, optionally filtered by status."""
    with _session() as s:
        q = s.query(Order).options(joinedload(Order.items)).filter(Order.customer_id == customer_id)
        if status:
            q = q.filter(Order.status == status)
        orders = q.order_by(Order.created_at.desc()).limit(limit).all()
        return [
            {
                "id": o.id, "status": o.status, "total": o.total,
                "is_gift": o.is_gift, "created_at": str(o.created_at),
                "items": [{"product_id": i.product_id, "quantity": i.quantity, "unit_price": i.unit_price} for i in o.items],
            }
            for o in orders
        ]


def get_order(order_id: str) -> dict:
    """Get full order details including items."""
    with _session() as s:
        o = s.query(Order).options(joinedload(Order.items)).filter(Order.id == order_id).first()
        if not o:
            return {"error": "Order not found"}
        return {
            "id": o.id, "customer_id": o.customer_id, "status": o.status,
            "total": o.total, "is_gift": o.is_gift, "gift_message": o.gift_message,
            "created_at": str(o.created_at),
            "items": [{"product_id": i.product_id, "quantity": i.quantity, "unit_price": i.unit_price} for i in o.items],
        }


def update_order_status(order_id: str, status: str, reason: str = "") -> dict:
    """Change order status."""
    with _session() as s:
        o = s.query(Order).filter(Order.id == order_id).first()
        if not o:
            return {"error": "Order not found"}
        o.status = status
        s.commit()
        return {"ok": True, "order_id": order_id, "status": status}


def cancel_order(order_id: str, reason: str = "") -> dict:
    """Cancel an order."""
    with _session() as s:
        o = s.query(Order).filter(Order.id == order_id).first()
        if not o:
            return {"error": "Order not found"}
        if o.status in ("delivered", "cancelled"):
            return {"error": f"Cannot cancel order in '{o.status}' status"}
        o.status = "cancelled"
        s.commit()
        return {"ok": True, "order_id": order_id, "reason": reason}


def get_shipment(shipment_id: str = "", order_id: str = "") -> dict | list[dict]:
    """Track a shipment by shipment ID or order ID."""
    with _session() as s:
        if shipment_id:
            sh = s.query(Shipment).filter(Shipment.id == shipment_id).first()
            if not sh:
                return {"error": "Shipment not found"}
            return {
                "id": sh.id, "order_id": sh.order_id, "carrier": sh.carrier,
                "tracking_number": sh.tracking_number, "status": sh.status,
                "estimated_delivery": sh.estimated_delivery, "actual_delivery": sh.actual_delivery,
                "last_location": sh.last_location,
            }
        elif order_id:
            shipments = s.query(Shipment).filter(Shipment.order_id == order_id).all()
            return [
                {
                    "id": sh.id, "carrier": sh.carrier, "tracking_number": sh.tracking_number,
                    "status": sh.status, "estimated_delivery": sh.estimated_delivery,
                    "last_location": sh.last_location,
                }
                for sh in shipments
            ]
        return {"error": "Provide shipment_id or order_id"}


def search_products(query: str = "", category: str = "", type: str = "", max_price: float = 0) -> list[dict]:
    """Search product catalog."""
    with _session() as s:
        q = s.query(Product)
        if query:
            q = q.filter(Product.name.ilike(f"%{query}%"))
        if category:
            q = q.filter(Product.category == category)
        if type:
            q = q.filter(Product.type == type)
        if max_price > 0:
            q = q.filter(Product.price <= max_price)
        products = q.limit(20).all()
        return [
            {"id": p.id, "name": p.name, "category": p.category, "type": p.type, "price": p.price, "stock": p.stock}
            for p in products
        ]


def get_product(product_id: str) -> dict:
    """Get product details."""
    with _session() as s:
        p = s.query(Product).filter(Product.id == product_id).first()
        if not p:
            return {"error": "Product not found"}
        return {
            "id": p.id, "name": p.name, "description": p.description,
            "category": p.category, "type": p.type, "price": p.price, "stock": p.stock,
        }


def check_stock(product_id: str) -> dict:
    """Check product availability."""
    with _session() as s:
        p = s.query(Product).filter(Product.id == product_id).first()
        if not p:
            return {"error": "Product not found"}
        return {"product_id": p.id, "stock": p.stock, "available": p.stock > 0}


def create_return(order_id: str, reason: str) -> dict:
    """Initiate a return for an order."""
    with _session() as s:
        o = s.query(Order).filter(Order.id == order_id).first()
        if not o:
            return {"error": "Order not found"}
        ret = Return(
            id=uuid4().hex[:12], order_id=order_id,
            customer_id=o.customer_id, reason=reason, status="requested",
        )
        s.add(ret)
        s.commit()
        return {"ok": True, "return_id": ret.id, "status": "requested"}


def update_return_status(return_id: str, status: str, refund_amount: float = 0) -> dict:
    """Update return status and optionally set refund amount."""
    with _session() as s:
        ret = s.query(Return).filter(Return.id == return_id).first()
        if not ret:
            return {"error": "Return not found"}
        ret.status = status
        if refund_amount > 0:
            ret.refund_amount = refund_amount
            ret.refund_method = "original_payment"
        s.commit()
        return {"ok": True, "return_id": return_id, "status": status}


def get_customer_returns(customer_id: str) -> list[dict]:
    """List customer's return history."""
    with _session() as s:
        returns = s.query(Return).filter(Return.customer_id == customer_id).all()
        return [
            {"id": r.id, "order_id": r.order_id, "reason": r.reason, "status": r.status, "refund_amount": r.refund_amount}
            for r in returns
        ]


def get_subscription(subscription_id: str = "", customer_id: str = "") -> dict | list[dict]:
    """Get subscription details."""
    with _session() as s:
        if subscription_id:
            sub = s.query(Subscription).filter(Subscription.id == subscription_id).first()
            if not sub:
                return {"error": "Subscription not found"}
            return {
                "id": sub.id, "customer_id": sub.customer_id, "product_id": sub.product_id,
                "plan": sub.plan, "status": sub.status, "auto_renew": sub.auto_renew,
                "current_period_end": sub.current_period_end,
            }
        elif customer_id:
            subs = s.query(Subscription).filter(Subscription.customer_id == customer_id).all()
            return [
                {"id": sub.id, "product_id": sub.product_id, "plan": sub.plan, "status": sub.status, "auto_renew": sub.auto_renew}
                for sub in subs
            ]
        return {"error": "Provide subscription_id or customer_id"}


def update_subscription(subscription_id: str, action: str) -> dict:
    """Modify subscription: pause, cancel, or resume."""
    with _session() as s:
        sub = s.query(Subscription).filter(Subscription.id == subscription_id).first()
        if not sub:
            return {"error": "Subscription not found"}
        if action == "pause":
            sub.status = "paused"
        elif action == "cancel":
            sub.status = "cancelled"
            sub.auto_renew = False
        elif action == "resume":
            sub.status = "active"
            sub.auto_renew = True
        else:
            return {"error": f"Unknown action: {action}. Use pause, cancel, or resume."}
        s.commit()
        return {"ok": True, "subscription_id": subscription_id, "status": sub.status}


def create_support_ticket(customer_id: str, priority: str, category: str, summary: str, order_id: str = "") -> dict:
    """Escalate to a human agent by creating a support ticket."""
    with _session() as s:
        ticket = SupportTicket(
            id=uuid4().hex[:12], customer_id=customer_id,
            order_id=order_id or None, priority=priority,
            category=category, summary=summary, status="open",
        )
        s.add(ticket)
        s.commit()
        return {"ok": True, "ticket_id": ticket.id, "status": "open"}


def apply_discount(customer_id: str, amount: float, reason: str, type: str = "one_time") -> dict:
    """Apply a discount or credit to a customer."""
    return {"ok": True, "customer_id": customer_id, "amount": amount, "reason": reason, "type": type, "applied": True}
