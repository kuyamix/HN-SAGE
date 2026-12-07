# src/main.py
import asyncio
import logging
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from passlib.context import CryptContext

from src.api import admin, auth
from src.api.auth import require_login
from src.api.routes import router as api_router
from src.config import (
    ADMIN_PASSWORD,
    ADMIN_USERNAME,
    ALLOW_REGISTRATION,
    AUTO_INGEST,
    SESSION_SECRET,
)
from src.core.retrieval import init_retrieval
from src.db import describe_path, get_db, migrate

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("main")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

DEFAULT_ADMIN_PASSWORD = "admin123"
BOOTSTRAP_STORIES = 10


async def auto_ingest_loop():
    """Refresh sources, rebuild the warehouse, and hot-reload the index hourly."""
    from src.ingest.sources.hackernews import run_hn_ingest
    from src.ingest.sources.lobsters import run_lobsters_ingest
    from src.scripts.etl import run_etl

    while True:
        try:
            log.info("Background task: fetching latest stories...")
            hn_count = await asyncio.to_thread(run_hn_ingest, 20)
            lob_count = await asyncio.to_thread(run_lobsters_ingest, 10)
            log.info("Background task: ingested %d HN, %d Lobsters.", hn_count, lob_count)

            await asyncio.to_thread(run_etl)
            await asyncio.to_thread(init_retrieval)
            log.info("Background task: warehouse and index reloaded.")

        except Exception:
            log.exception("Background task failed")

        await asyncio.sleep(3600)


def _hash_matches(password: str, hashed: str) -> bool:
    try:
        return pwd_context.verify(password, hashed)
    except Exception:
        return False


def _seed_admin() -> None:
    """Create the administrator, or reconcile it with the environment.

    The password is synchronised from ADMIN_PASSWORD on every boot rather than
    only at first insert, so changing the variable is enough to rotate it.
    """
    with get_db() as conn:
        row = conn.execute(
            "SELECT password_hash, role FROM users WHERE username = ?",
            (ADMIN_USERNAME,),
        ).fetchone()

        if row is None:
            conn.execute(
                "INSERT INTO users (username, password_hash, created_at, role) "
                "VALUES (?, ?, ?, 'admin')",
                (ADMIN_USERNAME, pwd_context.hash(ADMIN_PASSWORD), int(time.time())),
            )
            log.info("Seeded administrator account: %s", ADMIN_USERNAME)

        else:
            if row["role"] != "admin":
                conn.execute(
                    "UPDATE users SET role = 'admin' WHERE username = ?",
                    (ADMIN_USERNAME,),
                )
                log.info("Promoted %s to administrator.", ADMIN_USERNAME)

            if not _hash_matches(ADMIN_PASSWORD, row["password_hash"]):
                conn.execute(
                    "UPDATE users SET password_hash = ? WHERE username = ?",
                    (pwd_context.hash(ADMIN_PASSWORD), ADMIN_USERNAME),
                )
                log.info("Administrator password synchronised from ADMIN_PASSWORD.")

    if ADMIN_PASSWORD == DEFAULT_ADMIN_PASSWORD:
        log.warning(
            "Default admin password in use. Set ADMIN_PASSWORD before "
            "exposing this instance publicly."
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    report = describe_path()
    log.info(
        "DB path: %(path)s (parent exists: %(parent_exists)s, "
        "writable: %(parent_writable)s, file exists: %(file_exists)s)",
        report,
    )

    log.info("Ensuring schema...")
    migrate()

    _seed_admin()

    if SESSION_SECRET.startswith("dev-only"):
        log.warning("SESSION_SECRET is using the insecure development default.")
    if not ALLOW_REGISTRATION:
        log.info("Public registration disabled (REGISTRATION_KEY not set).")

    with get_db() as conn:
        story_count = conn.execute("SELECT COUNT(*) FROM stories").fetchone()[0]

    if story_count == 0:
        log.warning("Database is empty. Bootstrapping initial content...")
        from src.ingest.sources.hackernews import run_hn_ingest
        from src.scripts.etl import run_etl

        # Kept small on purpose: healthcheckTimeout is 300s, and ingesting
        # INGEST_LIMIT stories with comments takes several minutes.
        try:
            await asyncio.to_thread(run_hn_ingest, BOOTSTRAP_STORIES)
            await asyncio.to_thread(run_etl)
            log.info("Bootstrap complete.")
        except Exception:
            log.exception("Bootstrap failed; the hourly loop will retry.")

    log.info("Loading retrieval engine...")
    try:
        await asyncio.to_thread(init_retrieval)
    except Exception:
        log.exception("Could not load FAISS index")

    if AUTO_INGEST:
        log.info("Background ingestion enabled (hourly).")
        task = asyncio.create_task(auto_ingest_loop())
    else:
        log.info("Background ingestion disabled; trigger it from the admin panel.")
        task = None

    yield

    if task is not None:
        task.cancel()


app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 1. Authentication: /login, /register, /logout
app.include_router(auth.router)

# 2. Administration: /admin page and /api/admin/* endpoints
app.include_router(admin.router)

# 3. Application API: /health, /stories, /search, /ask/stream, /summarize, /analytics, /api/me
app.include_router(api_router)

# 4. Static assets, mounted under a prefix so they cannot shadow "/"
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


# 5. Protected application entrypoint
@app.get("/", response_class=FileResponse, dependencies=[Depends(require_login)])
async def serve_index():
    return FileResponse(STATIC_DIR / "index.html")
