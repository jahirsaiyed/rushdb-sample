"""Development-only endpoints for testing."""

from fastapi import APIRouter

from support_agent.api.auth import create_token

router = APIRouter(prefix="/api/v1/dev", tags=["dev"])


@router.post("/token", summary="Generate a dev JWT token")
def generate_dev_token(customer_id: str = "cust_001", role: str = "customer"):
    """Generate a JWT token for local development and Swagger UI testing.

    **Not for production use.**
    """
    token = create_token(customer_id, role)
    return {"token": token, "customer_id": customer_id, "role": role}
