from fastapi import APIRouter

from support_agent.api.conversations import router as conversations_router
from support_agent.api.customers import router as customers_router
from support_agent.api.dev import router as dev_router
from support_agent.api.health import router as health_router
from support_agent.api.websocket import router as ws_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(dev_router)
api_router.include_router(conversations_router)
api_router.include_router(customers_router)
api_router.include_router(ws_router)
