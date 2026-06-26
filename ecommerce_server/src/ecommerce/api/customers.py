from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ecommerce.db import get_db
from ecommerce.models import Customer
from ecommerce.api.schemas import CustomerOut

router = APIRouter(prefix="/api/customers", tags=["customers"])


@router.get("/{customer_id}", response_model=CustomerOut)
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(404, "Customer not found")
    return customer


@router.get("/by-email/{email}", response_model=CustomerOut)
def get_customer_by_email(email: str, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.email == email).first()
    if not customer:
        raise HTTPException(404, "Customer not found")
    return customer
