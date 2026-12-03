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


def create_session_token(username: str) -> str:
    return serializer.dumps({"user": username})


def verify_session_token(token: str):
    try:
        data = serializer.loads(token, max_age=SESSION_MAX_AGE)
        return data.get("user")
    except (SignatureExpired, BadTimeSignature):
        return None


def _cookie_is_secure(request: Request) -> bool:
    """Resolve the Secure flag: explicit config, else follow the request scheme."""
    if COOKIE_SECURE == "true":
        return True
    if COOKIE_SECURE == "false":
        return False
    # auto: trust the proxy header first, then the URL scheme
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


def _render(request: Request, *, is_register: bool, error: str | None = None):
    return templates.TemplateResponse(
        request,
        "login.html",
        {
            "request": request,
            "is_register": is_register,
            "allow_registration": ALLOW_REGISTRATION,
            "error": error,
        },
    )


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

    # bcrypt.verify is constant-time; the parameterised query prevents injection.
    if not user or not pwd_context.verify(password, user["password_hash"]):
        return _render(request, is_register=False, error="Invalid username or password")

    response = RedirectResponse(url="/", status_code=303)
    _set_session_cookie(response, create_session_token(username), request)
    return response


@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    if not ALLOW_REGISTRATION:
        return RedirectResponse(url="/login", status_code=303)
    return _render(request, is_register=True)


@router.post("/register")
async def register(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    registration_key: str = Form(""),
):
    if not ALLOW_REGISTRATION:
        raise HTTPException(status_code=403, detail="Registration is disabled.")

    check_rate_limit(request, "register", LOGIN_RATE_LIMIT, LOGIN_RATE_WINDOW)

    if not secrets.compare_digest(registration_key, REGISTRATION_KEY):
        return _render(request, is_register=True, error="Invalid registration key.")

    username = username.strip()
    if len(username) < 3:
        return _render(
            request, is_register=True, error="Username must be at least 3 characters."
        )
    if len(password) < 8:
        return _render(
            request, is_register=True, error="Password must be at least 8 characters."
        )

    with get_db() as conn:
        if conn.execute(
            "SELECT 1 FROM users WHERE username = ?", (username,)
        ).fetchone():
            return _render(
                request, is_register=True, error="That username is already taken."
            )

        conn.execute(
            "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
            (username, pwd_context.hash(password), int(time.time())),
        )
        conn.commit()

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
