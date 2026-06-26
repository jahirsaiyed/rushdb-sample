"""FastAPI application entry point."""

from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI

from support_agent.api.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    from support_agent.config import get_settings

    settings = get_settings()
    structlog.configure(
        processors=[
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(settings.log_level.upper()),
    )
    yield


OPENAPI_TAGS = [
    {"name": "health", "description": "Service health checks"},
    {"name": "conversations", "description": "Start, send messages, get history, and leave feedback on support conversations"},
    {"name": "customers", "description": "Admin endpoints for viewing and erasing customer memory (GDPR)"},
    {"name": "websocket", "description": "Real-time chat via WebSocket"},
]

app = FastAPI(
    title="Customer Support Agent",
    version="0.1.0",
    description=(
        "AI-powered customer support with deep memory.\n\n"
        "## Authentication\n"
        "All REST endpoints require a JWT Bearer token in the `Authorization` header.\n"
        "Use `POST /api/v1/dev/token` to generate a dev token.\n\n"
        "## Quick Start\n"
        "1. Get a token: `POST /api/v1/dev/token`\n"
        "2. Start a conversation: `POST /api/v1/conversations/`\n"
        "3. Send a message: `POST /api/v1/conversations/{id}/messages`"
    ),
    openapi_tags=OPENAPI_TAGS,
    lifespan=lifespan,
)
app.include_router(api_router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("support_agent.main:app", host="0.0.0.0", port=8000, reload=True)
