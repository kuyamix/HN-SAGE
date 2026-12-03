# src/api/auth.py
import secrets
import time
from pathlib import Path

from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from itsdangerous import BadTimeSignature, SignatureExpired, URLSafeTimedSerializer
from passlib.context import CryptContext

from src.api.ratelimit import check_rate_limit
from src.config import (
    ALLOW_REGISTRATION,
    COOKIE_SECURE,
    LOGIN_RATE_LIMIT,
    LOGIN_RATE_WINDOW,
    REGISTRATION_KEY,
    SESSION_SECRET,
)
from src.db import get_db

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
serializer = URLSafeTimedSerializer(SESSION_SECRET)

STATIC_DIR = Path(__file__).resolve().parent.parent.parent / "static"
templates = Jinja2Templates(directory=STATIC_DIR)

SESSION_COOKIE = "session_token"
SESSION_MAX_AGE = 86400  # 24 hours


# ------------------------------------------------------------------ session

def create_session_token(username: str) -> str:
    return serializer.dumps({"user": username})


def verify_session_token(token: str):
    try:
        return serializer.loads(token, max_age=SESSION_MAX_AGE).get("user")
    except (SignatureExpired, BadTimeSignature):
        return None


def _cookie_is_secure(request: Request) -> bool:
    if COOKIE_SECURE == "true":
        return True
    if COOKIE_SECURE == "false":
        return False
    proto = request.headers.get("x-forwarded-proto", "")
    if proto:
        return proto.split(",")[0].strip() == "https"
    return request.url.scheme == "https"


def _set_session_cookie(response, token: str, request: Request) -> None:
    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        httponly=True,
        secure=_cookie_is_secure(request),
        samesite="lax",
        max_age=SESSION_MAX_AGE,
    )


# ------------------------------------------------------------------ invites

def _invite_is_valid(token: str) -> bool:
    """True if the token exists and has not been consumed."""
    if not token:
        return False
    with get_db() as conn:
        row = conn.execute(
            "SELECT used_at FROM invites WHERE token = ?", (token,)
        ).fetchone()
    return bool(row) and row["used_at"] is None


def _consume_invite(conn, token: str, username: str) -> bool:
    """Atomically mark an invite used. Returns False if it was already taken."""
    cur = conn.execute(
        "UPDATE invites SET used_at = ?, used_by = ? WHERE token = ? AND used_at IS NULL",
        (int(time.time()), username, token),
    )
    return cur.rowcount == 1


# ------------------------------------------------------------------ rendering

def _render(
    request: Request,
    *,
    is_register: bool,
    error: str | None = None,
    invite_token: str | None = None,
):
    require_key = is_register and not invite_token and ALLOW_REGISTRATION
    return templates.TemplateResponse(
        request,
        "login.html",
        {
            "request": request,
            "is_register": is_register,
            "allow_registration": ALLOW_REGISTRATION,
            "invite_token": invite_token,
            "require_key": require_key,
            "error": error,
        },
    )


# ------------------------------------------------------------------ routes

@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return _render(request, is_register=False)


@router.post("/login")
async def login(request: Request, username: str = Form(...), password: str = Form(...)):
    check_rate_limit(request, "login", LOGIN_RATE_LIMIT, LOGIN_RATE_WINDOW)

    with get_db() as conn:
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()

    if not user or not pwd_context.verify(password, user["password_hash"]):
        return _render(request, is_register=False, error="Invalid username or password")

    response = RedirectResponse(url="/", status_code=303)
    _set_session_cookie(response, create_session_token(username), request)
    return response


@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request, invite: str = ""):
    invite = invite.strip()

    if invite:
        if _invite_is_valid(invite):
            return _render(request, is_register=True, invite_token=invite)
        return _render(
            request,
            is_register=True,
            error="That invite link is invalid or has already been used.",
            invite_token=None,
        )

    if not ALLOW_REGISTRATION:
        return RedirectResponse(url="/login", status_code=303)

    return _render(request, is_register=True)


@router.post("/register")
async def register(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    registration_key: str = Form(""),
    invite_token: str = Form(""),
):
    invite_token = invite_token.strip()

    if not invite_token and not ALLOW_REGISTRATION:
        raise HTTPException(status_code=403, detail="Registration is disabled.")

    check_rate_limit(request, "register", LOGIN_RATE_LIMIT, LOGIN_RATE_WINDOW)

    def fail(msg: str):
        # Preserve the invite context so the user can correct and retry
        return _render(
            request,
            is_register=True,
            error=msg,
            invite_token=invite_token or None,
        )

    # Path A: invite link. Path B: shared registration key.
    if not invite_token:
        if not secrets.compare_digest(registration_key, REGISTRATION_KEY):
            return fail("Invalid registration key.")

    username = username.strip()
    if len(username) < 3:
        return fail("Username must be at least 3 characters.")
    if len(password) < 8:
        return fail("Password must be at least 8 characters.")

    try:
        with get_db() as conn:
            if conn.execute(
                "SELECT 1 FROM users WHERE username = ?", (username,)
            ).fetchone():
                return fail("That username is already taken.")

            # Consume the invite in the same transaction as the user insert.
            # If the insert raises, the transaction rolls back and the invite
            # is NOT burned.
            if invite_token:
                if not _consume_invite(conn, invite_token, username):
                    return fail("That invite link is invalid or has already been used.")

            conn.execute(
                "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
                (username, pwd_context.hash(password), int(time.time())),
            )
            conn.commit()
    except Exception:
        return fail("Could not create the account. Please try again.")

    response = RedirectResponse(url="/", status_code=303)
    _set_session_cookie(response, create_session_token(username), request)
    return response


@router.get("/logout")
async def logout(request: Request):
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie(SESSION_COOKIE, secure=_cookie_is_secure(request))
    return response


async def require_login(request: Request):
    token = request.cookies.get(SESSION_COOKIE)
    if not token or not verify_session_token(token):
        raise HTTPException(status_code=307, headers={"Location": "/login"})
    return True
