"""JWT authentication middleware."""

from fastapi import Depends, HTTPException, Header
import jwt

from support_agent.config import get_settings


def verify_token(authorization: str = Header(default="")) -> dict:
    """Verify JWT token from Authorization header. Returns decoded payload."""
    if not authorization:
        raise HTTPException(401, "Missing authorization header")

    token = authorization.replace("Bearer ", "")
    try:
        payload = jwt.decode(token, get_settings().jwt_secret, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(401, "Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid token")


def create_token(customer_id: str, role: str = "customer") -> str:
    """Create a JWT token for testing/development."""
    import time
    payload = {
        "sub": customer_id,
        "role": role,
        "iat": int(time.time()),
        "exp": int(time.time()) + 86400,
    }
    return jwt.encode(payload, get_settings().jwt_secret, algorithm="HS256")
