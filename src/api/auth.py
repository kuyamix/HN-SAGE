# src/api/auth.py
import logging
import secrets
import time
from pathlib import Path

from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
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
log = logging.getLogger("api.auth")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
serializer = URLSafeTimedSerializer(SESSION_SECRET)

STATIC_DIR = Path(__file__).resolve().parent.parent.parent / "static"
templates = Jinja2Templates(directory=STATIC_DIR)

SESSION_COOKIE = "session_token"
SESSION_MAX_AGE = 86400  # 24 hours

REQUEST_RATE_LIMIT = 3      # access requests
REQUEST_RATE_WINDOW = 300   # per 5 minutes, per IP

# bcrypt hashes at most the first 72 bytes of a password and ignores the rest,
# so two different long passphrases would otherwise authenticate each other.
MAX_PASSWORD_BYTES = 72
MAX_USERNAME_CHARS = 32


# ------------------------------------------------------------------ session

def create_session_token(username: str) -> str:
    return serializer.dumps({"user": username})


def verify_session_token(token: str):
    """Return the username, or None for any invalid, expired or malformed token."""
    try:
        data = serializer.loads(token, max_age=SESSION_MAX_AGE)
    except SignatureExpired:
        return None
    except BadSignature:
        # Covers BadTimeSignature and plain signature mismatches.
        return None
    except Exception:
        # Defensive: never let a corrupt cookie raise a 500 on a protected route.
        log.warning("Unreadable session token rejected", exc_info=True)
        return None

    if not isinstance(data, dict):
        return None
    user = data.get("user")
    return user if isinstance(user, str) else None


def current_user(request: Request) -> str | None:
    token = request.cookies.get(SESSION_COOKIE)
    return verify_session_token(token) if token else None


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

def _invite_record(token: str):
    if not token:
        return None
    with get_db() as conn:
        return conn.execute("SELECT * FROM invites WHERE token = ?", (token,)).fetchone()


def _consume_invite(conn, token: str, username: str) -> bool:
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
    require_email: bool = False,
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
            # Only ask for an email when the invite is actually bound to one.
            # Invites minted from the admin panel have no address to check.
            "require_email": require_email,
            "error": error,
        },
    )


# ------------------------------------------------------------------ auth routes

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
        log.warning("Failed sign-in attempt for %r", username)
        return _render(request, is_register=False, error="Invalid username or password")

    log.info("Signed in: %s", username)
    response = RedirectResponse(url="/", status_code=303)
    _set_session_cookie(response, create_session_token(username), request)
    return response


@router.get("/logout")
async def logout(request: Request):
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie(SESSION_COOKIE, secure=_cookie_is_secure(request))
    return response


# ------------------------------------------------------------------ access requests

@router.get("/request-invite", response_class=HTMLResponse)
async def request_page(request: Request):
    return templates.TemplateResponse(
        request,
        "request_access.html",
        {"request": request, "sent": False, "error": None, "submitted_email": ""},
    )


@router.post("/request-invite")
async def request_invite(request: Request, email: str = Form(...)):
    check_rate_limit(request, "request-invite", REQUEST_RATE_LIMIT, REQUEST_RATE_WINDOW)

    raw_email = email
    email = email.strip().lower()

    def _fail(msg: str):
        return templates.TemplateResponse(
            request,
            "request_access.html",
            {"request": request, "sent": False, "error": msg, "submitted_email": raw_email},
        )

    if "@" not in email or "." not in email.split("@")[-1]:
        return _fail("Please enter a valid email address.")

    with get_db() as conn:
        existing = conn.execute(
            "SELECT id, status FROM invite_requests WHERE email = ? ORDER BY id DESC LIMIT 1",
            (email,),
        ).fetchone()

        if not existing or existing["status"] == "rejected":
            conn.execute(
                "INSERT INTO invite_requests (email, status, created_at) VALUES (?, 'pending', ?)",
                (email, int(time.time())),
            )
            log.info("Access request recorded for %s", email)

    # Always the same response: never reveal whether an address was already requested.
    return templates.TemplateResponse(
        request,
        "request_access.html",
        {"request": request, "sent": True, "error": None, "submitted_email": email},
    )


# ------------------------------------------------------------------ registration

@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request, invite: str = ""):
    invite = invite.strip()

    if invite:
        record = _invite_record(invite)
        if record and record["used_at"] is None:
            return _render(
                request,
                is_register=True,
                invite_token=invite,
                require_email=bool(record["email"]),
            )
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
    email: str = Form(""),
    registration_key: str = Form(""),
    invite_token: str = Form(""),
):
    invite_token = invite_token.strip()
    email = email.strip().lower()

    if not invite_token and not ALLOW_REGISTRATION:
        raise HTTPException(status_code=403, detail="Registration is disabled.")

    check_rate_limit(request, "register", LOGIN_RATE_LIMIT, LOGIN_RATE_WINDOW)

    # Read the invite before validating so a failed submission re-renders the
    # same set of fields the user was looking at.
    require_email = False
    if invite_token:
        with get_db() as conn:
            pre = conn.execute(
                "SELECT email FROM invites WHERE token = ?", (invite_token,)
            ).fetchone()
        require_email = bool(pre and pre["email"])

    def fail(msg: str):
        return _render(
            request,
            is_register=True,
            error=msg,
            invite_token=invite_token or None,
            require_email=require_email,
        )

    if not invite_token:
        # An empty REGISTRATION_KEY must never be a valid master key.
        if not REGISTRATION_KEY or not secrets.compare_digest(
            registration_key, REGISTRATION_KEY
        ):
            return fail("Invalid registration key.")

    username = username.strip()
    if len(username) < 3:
        return fail("Username must be at least 3 characters.")
    if len(username) > MAX_USERNAME_CHARS:
        return fail(f"Username must be {MAX_USERNAME_CHARS} characters or fewer.")
    if len(password) < 8:
        return fail("Password must be at least 8 characters.")
    if len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
        return fail(
            f"Password must be {MAX_PASSWORD_BYTES} bytes or fewer. "
            "Long passphrases are rejected because bcrypt ignores anything past that."
        )

    try:
        with get_db() as conn:
            if conn.execute(
                "SELECT 1 FROM users WHERE username = ?", (username,)
            ).fetchone():
                return fail("That username is already taken.")

            if invite_token:
                inv = conn.execute(
                    "SELECT * FROM invites WHERE token = ?", (invite_token,)
                ).fetchone()

                if not inv or inv["used_at"] is not None:
                    return fail("That invite link is invalid or has already been used.")

                bound = (inv["email"] or "").lower()
                if bound and bound != email:
                    return fail("This invitation was issued to a different email address.")

                # Conditional UPDATE keeps this race-safe under concurrent submits.
                if not _consume_invite(conn, invite_token, username):
                    return fail("That invite link is invalid or has already been used.")

            conn.execute(
                "INSERT INTO users (username, password_hash, created_at, role) "
                "VALUES (?, ?, ?, 'member')",
                (username, pwd_context.hash(password), int(time.time())),
            )
    except Exception:
        log.exception("Registration failed for username %r", username)
        return fail("Could not create the account. Please try again.")

    log.info("Registered new member: %s", username)
    response = RedirectResponse(url="/", status_code=303)
    _set_session_cookie(response, create_session_token(username), request)
    return response


# ------------------------------------------------------------------ dependencies

async def require_login(request: Request):
    if not current_user(request):
        raise HTTPException(status_code=307, headers={"Location": "/login"})
    return True


async def require_admin(request: Request) -> str:
    username = current_user(request)
    if not username:
        raise HTTPException(status_code=307, headers={"Location": "/login"})

    with get_db() as conn:
        row = conn.execute(
            "SELECT role FROM users WHERE username = ?", (username,)
        ).fetchone()

    if not row or row["role"] != "admin":
        raise HTTPException(status_code=403, detail="Administrator access required")

    return username
