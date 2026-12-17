#!/usr/bin/env python
"""Print the latest ETL audit rows from dw_etl_runs.

Run locally:
    python tools/etl_audit.py

Run in the Railway console (volume mounted at /data):
    python tools/etl_audit.py
"""
import os
import sqlite3
from pathlib import Path

DEFAULT_DB = Path(__file__).resolve().parent.parent / "data" / "hn.db"

raw = os.getenv("HN_DB")
if raw:
    raw = raw.strip().strip('"').strip("'")
db_path = raw or str(DEFAULT_DB)

if not Path(db_path).exists():
    raise SystemExit(f"database not found: {db_path}")

conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row

print(f"DB: {db_path}")
rows = conn.execute(
    "SELECT id, started_at, duration_ms, stories_read, facts_written, rejected, dimensions "
    "FROM dw_etl_runs ORDER BY id DESC LIMIT 5"
).fetchall()
for r in rows:
    print(dict(r))

facts = conn.execute("SELECT COUNT(*) FROM dw_fact_stories").fetchone()[0]
orphans = conn.execute(
    """
    SELECT COUNT(*)
    FROM dw_fact_stories f
    LEFT JOIN dw_dim_source ds ON ds.source_key = f.source_key
    LEFT JOIN dw_dim_author da ON da.author_key = f.author_key
    LEFT JOIN dw_dim_time dt ON dt.time_key = f.time_key
    WHERE ds.source_key IS NULL
       OR da.author_key IS NULL
       OR dt.time_key IS NULL
    """
).fetchone()[0]
print(f"dw_fact_stories={facts} orphaned_facts={orphans}")
conn.close()
