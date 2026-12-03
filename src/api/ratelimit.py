# src/api/ratelimit.py
"""In-memory fixed-window rate limiter.

Suitable for a single-process deployment. For multiple workers, back this
with Redis or move it to the reverse proxy.
"""
import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request

_attempts: dict[str, deque] = defaultdict(deque)


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def check_rate_limit(request: Request, bucket: str, limit: int, window: int) -> None:
    """Raise HTTP 429 when the client exceeds `limit` hits in `window` seconds."""
    key = f"{bucket}:{_client_ip(request)}"
    now = time.time()
    q = _attempts[key]

    while q and now - q[0] > window:
        q.popleft()

    if len(q) >= limit:
        raise HTTPException(
            status_code=429,
            detail="Too many attempts. Please wait and try again.",
        )

    q.append(now)
