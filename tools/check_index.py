# tools/check_index.py
"""Verify that the FAISS index and chunk_vectors agree."""
import sqlite3
from pathlib import Path

import faiss

BASE = Path(__file__).resolve().parent.parent
index = faiss.read_index(str(BASE / "data" / "hn.faiss"))

conn = sqlite3.connect(BASE / "data" / "hn.db")
rows = conn.execute("SELECT COUNT(*) FROM chunk_vectors").fetchone()[0]
chunks = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
distinct = conn.execute(
    "SELECT COUNT(*) FROM (SELECT DISTINCT story_id, chunk_idx FROM chunk_vectors)"
).fetchone()[0]
conn.close()

print(f"faiss_ntotal={index.ntotal} chunk_vectors={rows} chunks={chunks} distinct_pairs={distinct}")
if index.ntotal == rows == chunks == distinct:
    print("OK: index, mapping table and chunks agree one-to-one")
else:
    print("MISMATCH: rerun the rebuild before snapshotting")
