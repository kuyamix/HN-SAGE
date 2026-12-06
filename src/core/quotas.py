# src/core/quotas.py
"""Per-account AI call quotas backed by the usage_events table."""
import time

from fastapi import HTTPException

from src.config import QUOTA_ASK_PER_DAY, QUOTA_SUMMARIZE_PER_DAY
from src.db import get_db

WINDOW_SECONDS = 86400  # rolling 24 hours

LIMITS = {
    "ask": QUOTA_ASK_PER_DAY,
    "summarize": QUOTA_SUMMARIZE_PER_DAY,
}


def _window_start(seconds: int = WINDOW_SECONDS) -> int:
    return int(time.time()) - seconds


def get_role(username: str) -> str:
    with get_db() as conn:
        row = conn.execute(
            "SELECT role FROM users WHERE username = ?", (username,)
        ).fetchone()
    return row["role"] if row else "member"


def usage_count(username: str, endpoint: str, window: int = WINDOW_SECONDS) -> int:
    with get_db() as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM usage_events "
            "WHERE username = ? AND endpoint = ? AND created_at >= ?",
            (username, endpoint, _window_start(window)),
        ).fetchone()[0]


def record_usage(username: str, endpoint: str) -> None:
    with get_db() as conn:
        conn.execute(
            "INSERT INTO usage_events (username, endpoint, created_at) VALUES (?, ?, ?)",
            (username, endpoint, int(time.time())),
        )
        conn.commit()


def check_quota(username: str, endpoint: str) -> None:
    """Raise HTTP 429 when the account has exhausted its daily allowance.

    Administrators are recorded but never blocked.
    """
    if get_role(username) == "admin":
        return

    limit = LIMITS.get(endpoint, 0)
    if limit <= 0:
        return  # 0 or negative disables the limit for this endpoint

    used = usage_count(username, endpoint)
    if used >= limit:
        raise HTTPException(
            status_code=429,
            detail=(
                f"Daily limit reached for {endpoint} "
                f"({used}/{limit} in the last 24 hours). "
                "Try again later or contact an administrator."
            ),
        )


def snapshot(username: str) -> dict:
    """Current usage versus limits for one account."""
    role = get_role(username)
    return {
        "role": role,
        "exempt": role == "admin",
        "ask": {"used": usage_count(username, "ask"), "limit": LIMITS["ask"]},
        "summarize": {
            "used": usage_count(username, "summarize"),
            "limit": LIMITS["summarize"],
        },
    }
