from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ecommerce.db import get_db
from ecommerce.models import Product
from ecommerce.api.schemas import ProductOut

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("/", response_model=list[ProductOut])
def search_products(
    query: str | None = None,
    category: str | None = None,
    type: str | None = None,
    max_price: float | None = None,
    limit: int = Query(default=20, le=100),
    db: Session = Depends(get_db),
):
    q = db.query(Product)
    if query:
        q = q.filter(Product.name.ilike(f"%{query}%"))
    if category:
        q = q.filter(Product.category == category)
    if type:
        q = q.filter(Product.type == type)
    if max_price is not None:
        q = q.filter(Product.price <= max_price)
    return q.limit(limit).all()


@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: str, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(404, "Product not found")
    return product


@router.get("/{product_id}/stock")
def check_stock(product_id: str, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(404, "Product not found")
    return {"product_id": product_id, "stock": product.stock, "available": product.stock > 0}
