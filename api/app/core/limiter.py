import os
from fastapi import Request, HTTPException, status
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.config import settings

_enabled = os.environ.get("ENVIRONMENT", "development") != "testing"
limiter = Limiter(key_func=get_remote_address, enabled=_enabled)


async def public_read_limit(request: Request):
    """Rate-limit dependency for public GET endpoints (120/min)."""
    if not _enabled:
        return
    try:
        limiter._check_request_limit(request, None)
    except RateLimitExceeded:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests",
            headers={"Retry-After": "60"}
        )
    except Exception:
        pass
