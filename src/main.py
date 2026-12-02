# src/main.py
import logging
import asyncio
import time
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from passlib.context import CryptContext

from src.config import DB_PATH, INDEX_PATH
from src.db import migrate, get_db
from src.core.retrieval import init_retrieval
from src.api.routes import router as api_router
from src.api import auth
from src.api.auth import require_login

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("main")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def auto_ingest_loop():
    """Background task to fetch new stories every hour."""
    from src.ingest.sources.hackernews import run_hn_ingest
    from src.ingest.sources.lobsters import run_lobsters_ingest
    
    while True:
        try:
            log.info("Background Task: Fetching latest stories...")
            hn_count = await asyncio.to_thread(run_hn_ingest, 20)
            lob_count = await asyncio.to_thread(run_lobsters_ingest, 10)
            log.info(f"Background Task: Ingested {hn_count} HN, {lob_count} Lobsters.")
            
            from src.scripts.etl import run_etl
            await asyncio.to_thread(run_etl)
            
            init_retrieval() 
            log.info("Background Task: ETL and Index reloaded.")
            
        except Exception as e:
            log.error(f"Background Task Error: {e}")
            
        await asyncio.sleep(3600)

@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("Ensuring schema...")
    migrate()
    
    # Seed default admin user if table is empty
    with get_db() as conn:
        try:
            user_count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            if user_count == 0:
                hashed_pw = pwd_context.hash("admin123")
                conn.execute(
                    "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
                    ("admin", hashed_pw, int(time.time()))
                )
                conn.commit()
                log.info("Seeded default admin user (admin / admin123)")
        except Exception as e:
            log.warning(f"Could not seed users: {e}")
    
    with get_db() as conn:
        story_count = conn.execute("SELECT COUNT(*) FROM stories").fetchone()[0]
    
    if story_count == 0:
        log.warning("Database is empty! Bootstrapping initial data...")
        from src.ingest.sources.hackernews import run_hn_ingest
        from src.scripts.etl import run_etl
        
        await asyncio.to_thread(run_hn_ingest, 10)
        await asyncio.to_thread(run_etl)
        log.info("Bootstrap complete.")
        
    log.info("Loading retrieval engine...")
    try:
        init_retrieval()
    except Exception as e:
        log.error(f"Could not load FAISS index: {e}")
    
    task = asyncio.create_task(auto_ingest_loop())
    
    yield
    
    task.cancel()

app = FastAPI(lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# 1. Auth Routes (Public)
app.include_router(auth.router)

# 2. API Routes (Public, protected by session cookie in frontend)
app.include_router(api_router)

# 3. Serve Static Files
STATIC_DIR = Path(__file__).parent.parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# 4. Protected Frontend Entrypoint
@app.get("/", response_class=FileResponse, dependencies=[Depends(require_login)])
async def serve_index():
    return FileResponse(STATIC_DIR / "index.html")