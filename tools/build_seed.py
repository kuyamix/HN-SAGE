# tools/build_seed.py
"""Build a portable deployment snapshot from the local corpus."""
import shutil
import sqlite3
import tarfile
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SRC_DB = BASE / "data" / "hn.db"
SRC_FX = BASE / "data" / "hn.faiss"
OUT = BASE / "seed"
OUT.mkdir(exist_ok=True)

dst_db = OUT / "hn.db"
if dst_db.exists():
    dst_db.unlink()

# VACUUM INTO writes a consistent single-file copy, so an active WAL cannot
# leave you with a silently stale database.
src = sqlite3.connect(SRC_DB)
src.execute("VACUUM INTO ?", (str(dst_db),))
src.close()

# Strip machine-local accounts so the deployment seeds its own admin account.
c = sqlite3.connect(dst_db)
c.execute("DELETE FROM usage_events")
c.execute("DELETE FROM invite_requests")
c.execute("DELETE FROM invites")
c.execute("DELETE FROM users")
c.commit()
c.execute("VACUUM")

ver = c.execute("PRAGMA user_version").fetchone()[0]
stories = c.execute("SELECT COUNT(*) FROM stories").fetchone()[0]
chunks = c.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
vectors = c.execute("SELECT COUNT(*) FROM chunk_vectors").fetchone()[0]
facts = c.execute("SELECT COUNT(*) FROM dw_fact_stories").fetchone()[0]
c.close()

print(f"user_version={ver} stories={stories} chunks={chunks} "
      f"vectors={vectors} facts={facts}")
if ver != 7:
    raise SystemExit(f"unexpected schema version {ver}; expected 7")
if chunks != vectors:
    print("WARNING: chunk_vectors differs from chunks (duplicate rows from "
          "re-ingestion). Retrieval still works, but consider force_build_index().")

shutil.copy2(SRC_FX, OUT / "hn.faiss")

with tarfile.open(BASE / "seed.tar.gz", "w:gz") as t:
    t.add(OUT / "hn.db", arcname="hn.db")
    t.add(OUT / "hn.faiss", arcname="hn.faiss")

print("wrote seed.tar.gz ->", (BASE / "seed.tar.gz").stat().st_size // 1024, "KB")
