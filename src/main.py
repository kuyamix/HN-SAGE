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
    SESSION_SECRET,
)
from src.core.retrieval import init_retrieval
from src.db import get_db, migrate

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("main")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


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
            init_retrieval()
            log.info("Background task: warehouse and index reloaded.")

        except Exception as e:
            log.error("Background task error: %s", e)

        await asyncio.sleep(3600)


def _seed_admin() -> None:
    """Create the administrator account when the users table is empty."""
    with get_db() as conn:
        try:
            user_count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            if user_count > 0:
                # Ensure the configured admin actually holds the admin role
                conn.execute(
                    "UPDATE users SET role = 'admin' WHERE username = ?",
                    (ADMIN_USERNAME,),
                )
                conn.commit()
                return

            conn.execute(
                "INSERT INTO users (username, password_hash, created_at, role) "
                "VALUES (?, ?, ?, 'admin')",
                (ADMIN_USERNAME, pwd_context.hash(ADMIN_PASSWORD), int(time.time())),
            )
            conn.commit()
            log.info("Seeded administrator account: %s", ADMIN_USERNAME)

            if ADMIN_PASSWORD == "admin123":
                log.warning(
                    "Default admin password in use. Set ADMIN_PASSWORD before "
                    "exposing this instance publicly."
                )
        except Exception as e:
            log.warning("Could not seed users: %s", e)


@asynccontextmanager
async def lifespan(app: FastAPI):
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

        await asyncio.to_thread(run_hn_ingest, 10)
        await asyncio.to_thread(run_etl)
        log.info("Bootstrap complete.")

    log.info("Loading retrieval engine...")
    try:
        init_retrieval()
    except Exception as e:
        log.error("Could not load FAISS index: %s", e)

    task = asyncio.create_task(auto_ingest_loop())

    yield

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
