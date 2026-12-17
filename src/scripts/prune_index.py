# src/scripts/prune_index.py
"""Drop superseded vectors from FAISS and chunk_vectors without re-embedding.

Incremental ingestion appends a new vector whenever a chunk's content changes,
leaving the old vector and its chunk_vectors mapping row behind. This script
keeps only the latest vector for each current (story_id, chunk_idx) pair and
rewrites the FAISS index and mapping table one-to-one.

Usage:
    python -m src.scripts.prune_index
"""
import os

import faiss
import numpy as np

from src.config import INDEX_PATH
from src.db import get_db


def main() -> None:
    index = faiss.read_index(INDEX_PATH)
    all_vecs = index.reconstruct_n(0, index.ntotal)

    with get_db() as conn:
        chunk_rows = conn.execute(
            "SELECT story_id, chunk_idx FROM chunks"
        ).fetchall()
        vector_rows = conn.execute(
            "SELECT faiss_row, story_id, chunk_idx FROM chunk_vectors ORDER BY faiss_row"
        ).fetchall()

    current = {(r["story_id"], r["chunk_idx"]) for r in chunk_rows}

    latest: dict[tuple[str, int], int] = {}
    for r in vector_rows:
        pair = (r["story_id"], r["chunk_idx"])
        if pair in current:
            latest[pair] = r["faiss_row"]  # ordered by faiss_row, so the last wins

    pairs = sorted(latest)
    if not pairs:
        raise SystemExit("no current chunk vectors found; refusing to write an empty index")

    new_vecs = np.vstack([all_vecs[latest[p]] for p in pairs]).astype("float32")
    new_index = faiss.IndexFlatIP(new_vecs.shape[1])
    new_index.add(new_vecs)

    tmp_path = INDEX_PATH + ".tmp"
    faiss.write_index(new_index, tmp_path)
    os.replace(tmp_path, INDEX_PATH)

    with get_db() as conn:
        conn.execute("DELETE FROM chunk_vectors")
        conn.executemany(
            "INSERT INTO chunk_vectors (faiss_row, story_id, chunk_idx) VALUES (?,?,?)",
            [(i, sid, cidx) for i, (sid, cidx) in enumerate(pairs)],
        )

    print(
        f"pruned index: {index.ntotal} -> {new_index.ntotal} vectors "
        f"({len(current)} current chunks, {len(pairs)} mapped pairs)"
    )


if __name__ == "__main__":
    main()
