# src/api/auth.py
from fastapi import APIRouter, Request, Form, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from passlib.context import CryptContext
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadTimeSignature
from src.config import SESSION_SECRET
from src.db import get_db
from pathlib import Path
import time

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
serializer = URLSafeTimedSerializer(SESSION_SECRET)

STATIC_DIR = Path(__file__).parent.parent.parent / "static"
templates = Jinja2Templates(directory=STATIC_DIR)

def create_session_token(username: str):
    return serializer.dumps({"user": username})

def verify_session_token(token: str):
    try:
        data = serializer.loads(token, max_age=86400) # 24 hours
        return data.get("user")
    except (SignatureExpired, BadTimeSignature):
        return None

# --- Routes ---

@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html", {"request": request, "is_register": False})

@router.post("/login")
async def login(request: Request, username: str = Form(...), password: str = Form(...)):
    with get_db() as conn:
        user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    
    if not user or not pwd_context.verify(password, user["password_hash"]):
        return templates.TemplateResponse(request, "login.html", {
            "request": request, 
            "error": "Invalid username or password",
            "is_register": False
        })
    
    token = create_session_token(username)
    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(
        key="session_token", value=token, httponly=True, max_age=86400, samesite="lax"
    )
    return response

@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse(request, "login.html", {"request": request, "is_register": True})

@router.post("/register")
async def register(request: Request, username: str = Form(...), password: str = Form(...)):
    # 1. Validate input
    if len(password) < 6:
        return templates.TemplateResponse(request, "login.html", {
            "request": request, "error": "Password must be at least 6 characters", "is_register": True
        })
        
    with get_db() as conn:
        # 2. Check if user exists
        existing = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if existing:
            return templates.TemplateResponse(request, "login.html", {
                "request": request, "error": "Username already taken", "is_register": True
            })
            
        # 3. Hash password & save
        hashed_pw = pwd_context.hash(password)
        conn.execute(
            "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
            (username, hashed_pw, int(time.time()))
        )
        conn.commit()
        
    # 4. Log them in automatically
    token = create_session_token(username)
    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(
        key="session_token", value=token, httponly=True, max_age=86400, samesite="lax"
    )
    return response

@router.get("/logout")
async def logout():
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie("session_token")
    return response

async def require_login(request: Request):
    token = request.cookies.get("session_token")
    if not token or not verify_session_token(token):
        raise HTTPException(status_code=307, headers={"Location": "/login"})
    return True