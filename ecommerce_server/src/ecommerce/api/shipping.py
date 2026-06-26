from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ecommerce.db import get_db
from ecommerce.models import Shipment
from ecommerce.api.schemas import ShipmentOut

router = APIRouter(prefix="/api/shipping", tags=["shipping"])


@router.get("/order/{order_id}", response_model=list[ShipmentOut])
def get_shipments_by_order(order_id: str, db: Session = Depends(get_db)):
    return db.query(Shipment).filter(Shipment.order_id == order_id).all()


@router.get("/{shipment_id}", response_model=ShipmentOut)
def get_shipment(shipment_id: str, db: Session = Depends(get_db)):
    shipment = db.query(Shipment).filter(Shipment.id == shipment_id).first()
    if not shipment:
        raise HTTPException(404, "Shipment not found")
    return shipment
