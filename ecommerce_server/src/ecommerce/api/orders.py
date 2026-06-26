from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from ecommerce.db import get_db
from ecommerce.models import Order
from ecommerce.api.schemas import OrderOut, UpdateOrderStatusRequest

router = APIRouter(prefix="/api/orders", tags=["orders"])


@router.get("/customer/{customer_id}", response_model=list[OrderOut])
def get_customer_orders(
    customer_id: str,
    status: str | None = None,
    limit: int = Query(default=20, le=100),
    db: Session = Depends(get_db),
):
    q = db.query(Order).options(joinedload(Order.items)).filter(Order.customer_id == customer_id)
    if status:
        q = q.filter(Order.status == status)
    return q.order_by(Order.created_at.desc()).limit(limit).all()


@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: str, db: Session = Depends(get_db)):
    order = db.query(Order).options(joinedload(Order.items)).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(404, "Order not found")
    return order


@router.put("/{order_id}/status")
def update_order_status(order_id: str, body: UpdateOrderStatusRequest, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(404, "Order not found")
    order.status = body.status
    db.commit()
    return {"ok": True, "order_id": order_id, "status": body.status}


@router.post("/{order_id}/cancel")
def cancel_order(order_id: str, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(404, "Order not found")
    if order.status in ("delivered", "cancelled"):
        raise HTTPException(400, f"Cannot cancel order in '{order.status}' status")
    order.status = "cancelled"
    db.commit()
    return {"ok": True, "order_id": order_id}
