from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ecommerce.db import get_db
from ecommerce.models import Return, Order
from ecommerce.api.schemas import ReturnOut, CreateReturnRequest, UpdateReturnStatusRequest

router = APIRouter(prefix="/api/returns", tags=["returns"])


@router.get("/customer/{customer_id}", response_model=list[ReturnOut])
def get_customer_returns(customer_id: str, db: Session = Depends(get_db)):
    return db.query(Return).filter(Return.customer_id == customer_id).all()


@router.post("/", response_model=ReturnOut)
def create_return(body: CreateReturnRequest, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == body.order_id).first()
    if not order:
        raise HTTPException(404, "Order not found")
    ret = Return(
        id=uuid4().hex[:12],
        order_id=body.order_id,
        customer_id=order.customer_id,
        reason=body.reason,
        status="requested",
    )
    db.add(ret)
    db.commit()
    db.refresh(ret)
    return ret


@router.put("/{return_id}/status")
def update_return_status(return_id: str, body: UpdateReturnStatusRequest, db: Session = Depends(get_db)):
    ret = db.query(Return).filter(Return.id == return_id).first()
    if not ret:
        raise HTTPException(404, "Return not found")
    ret.status = body.status
    if body.refund_amount is not None:
        ret.refund_amount = body.refund_amount
    db.commit()
    return {"ok": True, "return_id": return_id, "status": body.status}
