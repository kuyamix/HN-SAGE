# src/db.py
"""Shared DB connection, path diagnostics, and migration runner."""
import logging
import os
import sqlite3
from contextlib import contextmanager
from typing import Iterator

from src.config import DB_PATH, MIGRATIONS_DIR

log = logging.getLogger("hn_db")


def resolved_db_path() -> str:
    """Absolute database path, with any stray quotes removed."""
    return os.path.abspath(str(DB_PATH).strip().strip('"').strip("'"))


def describe_path() -> dict:
    """Snapshot of the resolved path for startup logging."""
    path = resolved_db_path()
    parent = os.path.dirname(path) or "."
    return {
        "path": path,
        "parent": parent,
        "parent_exists": os.path.isdir(parent),
        "parent_writable": os.access(parent, os.W_OK),
        "file_exists": os.path.exists(path),
    }


def _prepare_parent(path: str) -> None:
    """Validate the database directory.

    The directory is never created here on purpose. In this deployment it is a
    Railway volume mount: if it is missing, creating it would silently put the
    database on ephemeral container storage, so every redeploy would lose all
    users, invites and stories. Failing loudly is the safer behaviour.
    """
    parent = os.path.dirname(path) or "."

    if os.path.isdir(parent):
        if os.access(parent, os.W_OK):
            return
        raise RuntimeError(
            f"Database directory {parent!r} exists but is not writable "
            f"(HN_DB={DB_PATH!r}). A Railway volume can only be mounted by a "
            "single replica: check the service is not scaled above 1 instance."
        )

    raise RuntimeError(
        f"Database directory {parent!r} does not exist (HN_DB={DB_PATH!r}). "
        "On Railway this means no volume is mounted at that path. Attach a "
        "volume with mount path /data, keep the service at exactly one "
        "replica, and make sure HN_DB holds no surrounding quotes."
    )


def _connect() -> sqlite3.Connection:
    path = resolved_db_path()
    _prepare_parent(path)
    conn = sqlite3.connect(path, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA synchronous = NORMAL")
    conn.execute("PRAGMA busy_timeout = 30000")
    return conn


@contextmanager
def get_db() -> Iterator[sqlite3.Connection]:
    """Connection context manager: commits on success, rolls back on error.

    Note: `with sqlite3.Connection` only manages the transaction; it never
    closes the connection. Every `with get_db() as conn:` call site in this
    codebase relied on that, leaking one file handle per request until the
    garbage collector ran. This wrapper closes deterministically.
    """
    conn = _connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def current_version(conn) -> int:
    return conn.execute("PRAGMA user_version").fetchone()[0]


def _set_version(conn, v: int):
    conn.execute(f"PRAGMA user_version = {int(v)}")


def _check_table_exists(conn, table_name):
    return conn.execute(
        "SELECT count(*) FROM sqlite_master WHERE type='table' AND name=?",
        (table_name,),
    ).fetchone()[0] > 0


def migrate(target: int | None = None):
    """Apply pending migrations in order. Idempotent (tracked by user_version)."""
    conn = _connect()
    try:
        cur = current_version(conn)

        # Brand new DB file: step back to -1 so migration 000 runs.
        if cur == 0 and not _check_table_exists(conn, "stories"):
            cur = -1

        if target is None:
            target = _discover_latest()
        if cur >= target:
            log.info("DB already at version %d", cur)
            return cur

        for v in range(cur + 1, target + 1):
            f = _find_migration(v)
            if f is None:
                raise RuntimeError(f"No migration file for version {v}")
            log.info("Applying migration %s", f.name)
            conn.executescript(f.read_text(encoding="utf-8"))
            _set_version(conn, v)
            conn.commit()
        log.info("DB migrated to version %d", target)
        return target
    finally:
        conn.close()


def _discover_latest() -> int:
    if not MIGRATIONS_DIR.exists():
        return 0
    vs = []
    for f in MIGRATIONS_DIR.glob("*.sql"):
        try:
            vs.append(int(f.name.split("_", 1)[0]))
        except ValueError:
            continue
    return max(vs) if vs else 0


def _find_migration(v: int):
    for f in MIGRATIONS_DIR.glob(f"{v:03d}_*.sql"):
        return f
    return None


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    migrate()
