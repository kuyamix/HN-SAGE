# src/api/auth.py
from fastapi import APIRouter, Request, Form, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from passlib.context import CryptContext
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadTimeSignature
from src.config import SESSION_SECRET
from pathlib import Path

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
serializer = URLSafeTimedSerializer(SESSION_SECRET)

templates = Jinja2Templates(directory=Path(__file__).parent.parent.parent / "static")

# Dummy user database (in a real app, this would be a SQLite table)
# Password for "admin" is "password123"
FAKE_USERS_DB = {
    "admin": pwd_context.hash("password123")
}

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
    return templates.TemplateResponse("login.html", {"request": request})

@router.post("/login")
async def login(request: Request, username: str = Form(...), password: str = Form(...)):
    hashed_pw = FAKE_USERS_DB.get(username)
    if not hashed_pw or not pwd_context.verify(password, hashed_pw):
        return templates.TemplateResponse("login.html", {
            "request": request, 
            "error": "Invalid username or password"
        })
    
    # Create session cookie
    token = create_session_token(username)
    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(
        key="session_token", 
        value=token, 
        httponly=True, 
        max_age=86400,
        samesite="lax"
    )
    return response

@router.get("/logout")
async def logout():
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie("session_token")
    return response

# --- Dependency for protecting routes ---
async def require_login(request: Request):
    token = request.cookies.get("session_token")
    if not token or not verify_session_token(token):
        raise HTTPException(status_code=307, headers={"Location": "/login"})
    return True