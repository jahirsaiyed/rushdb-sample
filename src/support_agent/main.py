"""FastAPI application entry point."""

import structlog
from fastapi import FastAPI

from support_agent.api.router import api_router
from support_agent.config import get_settings

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.make_filtering_bound_logger(get_settings().log_level.upper()),
)

app = FastAPI(
    title="Customer Support Agent",
    version="0.1.0",
    description="AI-powered customer support with deep memory",
)
app.include_router(api_router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("support_agent.main:app", host="0.0.0.0", port=8000, reload=True)
