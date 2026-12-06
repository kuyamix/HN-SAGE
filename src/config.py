# src/config.py
import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env from the project root if present. Real environment variables win.
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

# --- Paths ---
DB_PATH = os.getenv("HN_DB", str(DATA_DIR / "hn.db"))
INDEX_PATH = os.getenv("HN_INDEX", str(DATA_DIR / "hn.faiss"))
IDS_PATH = os.getenv("HN_IDS", str(DATA_DIR / "ids.json"))
MIGRATIONS_DIR = BASE_DIR / "migrations"

# --- Models ---
EMBED_MODEL = os.getenv("EMBED_MODEL", "all-MiniLM-L6-v2")

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")

LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-chat")

# --- Ingestion ---
INGEST_LIMIT = int(os.getenv("INGEST_LIMIT", "300"))
COMMENTS_PER_STORY = int(os.getenv("COMMENTS_PER_STORY", "10"))
HN_DEPTH = int(os.getenv("HN_COMMENT_DEPTH", "1"))
PRUNE_REBUILD_THRESHOLD = float(os.getenv("PRUNE_REBUILD_THRESHOLD", "0.05"))

# --- Retrieval ---
RETRIEVAL_MODE = os.getenv("RETRIEVAL_MODE", "hybrid")
MMR_LAMBDA = float(os.getenv("MMR_LAMBDA", "0.7"))

# --- Session & access control ---
SESSION_SECRET = os.getenv("SESSION_SECRET", "dev-only-insecure-session-secret-change-me")
REGISTRATION_KEY = os.getenv("REGISTRATION_KEY", "")
ALLOW_REGISTRATION = bool(REGISTRATION_KEY)
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "auto").lower()

LOGIN_RATE_LIMIT = int(os.getenv("LOGIN_RATE_LIMIT", "5"))
LOGIN_RATE_WINDOW = int(os.getenv("LOGIN_RATE_WINDOW", "60"))

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

PUBLIC_BASE_URL = os.getenv("PUBLIC_BASE_URL", "http://localhost:8000").rstrip("/")

# --- Outbound email (optional) ---
# Leave SMTP_HOST empty to disable sending; the admin panel then shows a
# copyable invite link instead.
SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
SMTP_FROM = os.getenv("SMTP_FROM", "")
SMTP_USE_TLS = os.getenv("SMTP_USE_TLS", "true").lower() in ("1", "true", "yes")

# Deprecated: replaced by session auth. Kept for backward compatibility.
SECRET_API_KEY = os.getenv("SECRET_API_KEY", "dev-key-123")

# --- Per-account AI quotas (rolling 24 hours) --------------------------------
QUOTA_ASK_PER_DAY = int(os.getenv("QUOTA_ASK_PER_DAY", "50"))
QUOTA_SUMMARIZE_PER_DAY = int(os.getenv("QUOTA_SUMMARIZE_PER_DAY", "30"))
