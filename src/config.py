# src/config.py
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env from the project root if present. Real environment variables win.
load_dotenv(BASE_DIR / ".env")

# --- Environment helpers ----------------------------------------------------
# Railway's raw variable editor treats quotes as literal characters, so a value
# pasted as HN_DB="/data/hn.db" arrives with the quotes attached. These helpers
# make the app tolerant of that, and of stray trailing whitespace.
#
# _env    : whitespace + one layer of surrounding quotes stripped. Use for
#           paths, URLs, model names, numbers, enums.
# _secret : whitespace only. Use for values a human sets by hand, where a
#           leading or trailing quote could legitimately be part of the secret.


def _env(name: str, default: str | None = None) -> str | None:
    raw = os.getenv(name, default)
    if raw is None:
        return None
    return raw.strip().strip('"').strip("'").strip()


def _secret(name: str, default: str | None = None) -> str | None:
    raw = os.getenv(name, default)
    return raw.strip() if raw is not None else None


DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

# --- Paths ------------------------------------------------------------------
DB_PATH = _env("HN_DB", str(DATA_DIR / "hn.db"))
INDEX_PATH = _env("HN_INDEX", str(DATA_DIR / "hn.faiss"))
IDS_PATH = _env("HN_IDS", str(DATA_DIR / "ids.json"))
MIGRATIONS_DIR = BASE_DIR / "migrations"

# --- Models -----------------------------------------------------------------
EMBED_MODEL = _env("EMBED_MODEL", "all-MiniLM-L6-v2")

LLM_PROVIDER = (_env("LLM_PROVIDER", "ollama") or "ollama").lower()
OLLAMA_MODEL = _env("OLLAMA_MODEL", "llama3.2")
OLLAMA_URL = _env("OLLAMA_URL", "http://localhost:11434")

LLM_API_KEY = _secret("LLM_API_KEY", "")
LLM_BASE_URL = _env("LLM_BASE_URL", "https://api.deepseek.com/v1")
LLM_MODEL = _env("LLM_MODEL", "deepseek-chat")

# --- Ingestion --------------------------------------------------------------
INGEST_LIMIT = int(_env("INGEST_LIMIT", "300"))
COMMENTS_PER_STORY = int(_env("COMMENTS_PER_STORY", "10"))
HN_DEPTH = int(_env("HN_COMMENT_DEPTH", "1"))
PRUNE_REBUILD_THRESHOLD = float(_env("PRUNE_REBUILD_THRESHOLD", "0.05"))

# --- Background processing --------------------------------------------------
# The hourly refresh loop is opt-out. Each run costs several minutes of CPU on a
# small instance, and on a host that sleeps when idle it fires again on every
# wake, so it only runs when explicitly enabled.
AUTO_INGEST = (_env("AUTO_INGEST", "1") or "1").lower() in ("1", "true", "yes")

# --- Retrieval --------------------------------------------------------------
RETRIEVAL_MODE = (_env("RETRIEVAL_MODE", "hybrid") or "hybrid").lower()
MMR_LAMBDA = float(_env("MMR_LAMBDA", "0.7"))

# Sufficiency gate: refuse before calling the LLM when the best semantic match
# is below this cosine similarity. Calibrated on the live corpus with
# tools/calibrate_gate.py (answerable 0.421-0.686, negatives 0.321-0.483).
MIN_TOP_SIMILARITY = float(_env("MIN_TOP_SIMILARITY", "0.40"))

# --- Session & access control -----------------------------------------------
SESSION_SECRET = _secret("SESSION_SECRET", "")
if not SESSION_SECRET or SESSION_SECRET.startswith("dev-only"):
    raise RuntimeError(
        "SESSION_SECRET must be set to a strong random value "
        "(64+ characters, e.g. secrets.token_urlsafe(48))."
    )
REGISTRATION_KEY = _secret("REGISTRATION_KEY", "")
ALLOW_REGISTRATION = bool(REGISTRATION_KEY)
COOKIE_SECURE = (_env("COOKIE_SECURE", "auto") or "auto").lower()

LOGIN_RATE_LIMIT = int(_env("LOGIN_RATE_LIMIT", "5"))
LOGIN_RATE_WINDOW = int(_env("LOGIN_RATE_WINDOW", "60"))

ADMIN_USERNAME = _secret("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = _secret("ADMIN_PASSWORD", "")
if not ADMIN_PASSWORD or ADMIN_PASSWORD == "admin123":
    raise RuntimeError(
        "ADMIN_PASSWORD must be set to a strong, non-default value before startup."
    )

PUBLIC_BASE_URL = (_env("PUBLIC_BASE_URL", "http://localhost:8000") or "").rstrip("/")

# --- Outbound email (optional) ----------------------------------------------
# Leave SMTP_HOST empty to disable sending; the admin panel then shows a
# copyable invite link instead.
SMTP_HOST = _env("SMTP_HOST", "")
SMTP_PORT = int(_env("SMTP_PORT", "587"))
SMTP_USER = _env("SMTP_USER", "")
SMTP_PASSWORD = _secret("SMTP_PASSWORD", "")
SMTP_FROM = _env("SMTP_FROM", "")
SMTP_USE_TLS = (_env("SMTP_USE_TLS", "true") or "true").lower() in ("1", "true", "yes")

# Deprecated: replaced by session auth. Kept for backward compatibility.
SECRET_API_KEY = _secret("SECRET_API_KEY", "dev-key-123")

# --- Per-account AI quotas (rolling 24 hours) -------------------------------
QUOTA_ASK_PER_DAY = int(_env("QUOTA_ASK_PER_DAY", "50"))
QUOTA_SUMMARIZE_PER_DAY = int(_env("QUOTA_SUMMARIZE_PER_DAY", "30"))
