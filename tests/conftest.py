"""Shared fixtures.

Environment variables are set BEFORE src is imported, because src.config reads
the environment at module import time.
"""
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

TMP = Path(__file__).resolve().parent / ".tmp"
TMP.mkdir(exist_ok=True)
DB = TMP / "test.db"
INDEX = TMP / "test.faiss"

os.environ["HN_DB"] = str(DB)
os.environ["HN_INDEX"] = str(INDEX)
os.environ["HN_IDS"] = str(TMP / "ids.json")
os.environ["AUTO_INGEST"] = "0"
os.environ["SESSION_SECRET"] = "test-secret-not-for-production-use-only"
os.environ["REGISTRATION_KEY"] = ""
os.environ["ADMIN_USERNAME"] = "admin"
os.environ["ADMIN_PASSWORD"] = "test-admin-password"
os.environ["COOKIE_SECURE"] = "false"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
# Use the existing Hugging Face cache. A fresh HF_HOME forces a ~90 MB download
# and, on an unreliable connection, several minutes of DNS retries.
os.environ.setdefault("HF_HUB_OFFLINE", "1")
# Small limits so the quota tests can reach them without 50 calls.
os.environ["QUOTA_ASK_PER_DAY"] = "2"
os.environ["QUOTA_SUMMARIZE_PER_DAY"] = "2"


@pytest.fixture(scope="session", autouse=True)
def database():
    """Fresh database and index for the whole session."""
    for suffix in ("", "-wal", "-shm"):
        Path(str(DB) + suffix).unlink(missing_ok=True)
    INDEX.unlink(missing_ok=True)

    from src.db import migrate

    migrate()
    yield


@pytest.fixture(scope="session")
def corpus(database):
    """Three stories, three chunks, and a 3-vector FAISS index in production shape."""
    import faiss
    import numpy as np

    from src.config import INDEX_PATH
    from src.db import get_db

    rows = [
        ("hn:1", "hn", "1", "Rust memory safety", "https://example.com/rust",
         "alice", 120, 30, 1700000000,
         "Rust memory safety guarantees and the borrow checker rules"),
        ("hn:2", "hn", "2", "Python performance optimization", "https://example.com/python",
         "bob", 80, 12, 1700000500,
         "Python performance optimization using profiling and caching"),
        ("lobsters:3", "lobsters", "3", "Go concurrency patterns", "https://example.com/go",
         "carol", 45, 8, 1700001000,
         "Go concurrency patterns with goroutines and channels"),
    ]

    with get_db() as conn:
        for i, (sid, source, native, title, url, author, score, desc, ts, doc) in enumerate(rows):
            conn.execute(
                "INSERT OR REPLACE INTO stories "
                "(id, source_id, native_id, title, url, by, score, descendants, time) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (sid, source, native, title, url, author, score, desc, ts),
            )
            conn.execute(
                "INSERT OR REPLACE INTO chunks "
                "(story_id, chunk_idx, chunk_kind, parent_id, depth, doc, doc_hash) "
                "VALUES (?,?,?,?,?,?,?)",
                (sid, 0, "title", None, 0, doc, "hash-" + sid),
            )
            conn.execute(
                "INSERT INTO chunk_vectors (faiss_row, story_id, chunk_idx) VALUES (?,?,?)",
                (i, sid, 0),
            )

    rng = np.random.default_rng(42)
    vectors = rng.normal(size=(len(rows), 384)).astype("float32")
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)

    index = faiss.IndexFlatIP(384)
    index.add(vectors)
    faiss.write_index(index, str(INDEX_PATH))

    yield rows


@pytest.fixture(scope="session")
def client(corpus):
    """HTTP client; the app's lifespan loads the tiny index and seeds the admin."""
    from fastapi.testclient import TestClient

    from src.main import app

    with TestClient(app) as c:
        yield c


@pytest.fixture
def anon_client(corpus):
    """Client with no session cookie."""
    from fastapi.testclient import TestClient

    from src.main import app

    with TestClient(app) as c:
        c.cookies.clear()
        yield c
