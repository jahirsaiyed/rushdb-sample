from datetime import datetime

from pydantic import BaseModel, field_validator


class CustomerOut(BaseModel):
    id: str
    name: str
    email: str
    phone: str | None = None
    tier: str

    model_config = {"from_attributes": True}


class ProductOut(BaseModel):
    id: str
    name: str
    description: str | None = None
    category: str | None = None
    type: str
    price: float
    stock: int

    model_config = {"from_attributes": True}


class OrderItemOut(BaseModel):
    id: str
    product_id: str
    quantity: int
    unit_price: float

    model_config = {"from_attributes": True}


class OrderOut(BaseModel):
    id: str
    customer_id: str
    status: str
    total: float
    is_gift: bool
    gift_message: str | None = None
    created_at: str
    items: list[OrderItemOut] = []

    model_config = {"from_attributes": True}

    @field_validator("created_at", mode="before")
    @classmethod
    def serialize_created_at(cls, v: object) -> str:
        if isinstance(v, datetime):
            return v.isoformat()
        return str(v)


class ShipmentOut(BaseModel):
    id: str
    order_id: str
    carrier: str | None = None
    tracking_number: str | None = None
    status: str
    estimated_delivery: str | None = None
    actual_delivery: str | None = None
    last_location: str | None = None

    model_config = {"from_attributes": True}


class ReturnOut(BaseModel):
    id: str
    order_id: str
    customer_id: str
    reason: str | None = None
    status: str
    refund_amount: float | None = None
    refund_method: str | None = None

    model_config = {"from_attributes": True}


class CreateReturnRequest(BaseModel):
    order_id: str
    reason: str


class UpdateReturnStatusRequest(BaseModel):
    status: str
    refund_amount: float | None = None


class UpdateOrderStatusRequest(BaseModel):
    status: str
    reason: str | None = None


class ApplyDiscountRequest(BaseModel):
    amount: float
    reason: str
    type: str = "one_time"
