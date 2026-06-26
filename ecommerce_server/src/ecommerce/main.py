from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import create_engine

from ecommerce.db import Base, get_db as _get_db
from ecommerce.api.customers import router as customers_router
from ecommerce.api.orders import router as orders_router
from ecommerce.api.products import router as products_router
from ecommerce.api.returns import router as returns_router
from ecommerce.api.shipping import router as shipping_router

_engine = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _engine
    _engine = create_engine("sqlite:///ecommerce.db")
    Base.metadata.create_all(_engine)

    def get_db():
        yield from _get_db(_engine)

    # Only set the override if tests haven't already configured one
    if _get_db not in app.dependency_overrides:
        app.dependency_overrides[_get_db] = get_db
    yield


OPENAPI_TAGS = [
    {"name": "customers", "description": "Customer lookup by ID or email"},
    {"name": "orders", "description": "Order management — view, update status, cancel"},
    {"name": "products", "description": "Product catalog — search, details, stock levels"},
    {"name": "returns", "description": "Return requests — create, update status, list by customer"},
    {"name": "shipping", "description": "Shipment tracking by order or shipment ID"},
]

app = FastAPI(
    title="Ecommerce Server",
    version="0.1.0",
    description=(
        "Backend ecommerce API with SQLite.\n\n"
        "Provides customer, order, product, return, and shipping data "
        "used by the AI support agent via MCP tools."
    ),
    openapi_tags=OPENAPI_TAGS,
    lifespan=lifespan,
)
app.include_router(customers_router)
app.include_router(orders_router)
app.include_router(products_router)
app.include_router(returns_router)
app.include_router(shipping_router)


@app.get("/health")
def health():
    return {"status": "ok"}
