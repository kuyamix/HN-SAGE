# src/core/retrieval.py
import json
import logging

import faiss
import numpy as np

from src.config import INDEX_PATH, RETRIEVAL_MODE, MMR_LAMBDA, EMBED_MODEL
from src.core.embedder import get_model
from src.db import get_db

log = logging.getLogger("core.retrieval")
state = {}

RRF_K = 60
DEFAULT_POOL = 30


def init_retrieval():
    log.info("Attaching shared embedding model...")
    state["model"] = get_model()

    log.info("Loading FAISS index...")
    state["index"] = faiss.read_index(INDEX_PATH)
    state["all_vectors"] = state["index"].reconstruct_n(0, state["index"].ntotal)

    log.info("Loading chunk_vectors...")
    with get_db() as conn:
        rows = conn.execute(
            "SELECT faiss_row, story_id, chunk_idx FROM chunk_vectors ORDER BY faiss_row"
        ).fetchall()

    # faiss_row -> (story_id, chunk_idx)
    state["row_to_pair"] = {r["faiss_row"]: (r["story_id"], r["chunk_idx"]) for r in rows}

    # (story_id, chunk_idx) -> faiss_row   (for retrieving the MATCHED passage vector)
    state["pair_to_row"] = {
        (r["story_id"], r["chunk_idx"]): r["faiss_row"] for r in rows
    }

    log.info("Retrieval ready: %d vectors", state["index"].ntotal)


# ---------------------------------------------------------------- helpers

def get_story_rows(conn, story_ids):
    if not story_ids:
        return {}
    qs = ",".join("?" * len(story_ids))
    rows = conn.execute(f"SELECT * FROM stories WHERE id IN ({qs})", story_ids).fetchall()
    return {r["id"]: dict(r) for r in rows}


def to_hit(row, similarity, matched_chunk_idx, matched_doc):
    return {
        "id": row["id"],
        "title": row["title"],
        "url": row["url"],
        "by": row["by"],
        "score": row["score"],
        "descendants": row.get("descendants", 0),
        "time": row.get("time", 0),
        "text": row.get("text") or "",
        "comments": json.loads(row.get("comments_json") or "[]"),
        "similarity": round(float(similarity), 3),
        "matched_chunk_idx": matched_chunk_idx,
        "matched_doc": matched_doc,
        "source": row.get("source_id", "hn"),
    }


def _encode(text):
    return state["model"].encode([text], normalize_embeddings=True).astype("float32")


# ---------------------------------------------------------------- retrievers

def _vector_search(qvec, k):
    """Dense search. Returns {story_id: (score, chunk_idx, doc)} for the BEST chunk per story."""
    index, row_to_pair = state["index"], state["row_to_pair"]
    k = min(k, index.ntotal)
    if k <= 0 or index.ntotal == 0:
        return {}

    scores, idxs = index.search(qvec, k)
    best = {}
    doc_cache = {}

    with get_db() as conn:
        for score, i in zip(scores[0], idxs[0]):
            if i < 0:
                continue
            pair = row_to_pair.get(int(i))
            if not pair:
                continue
            sid, cidx = pair

            key = (sid, cidx)
            if key not in doc_cache:
                r = conn.execute(
                    "SELECT doc FROM chunks WHERE story_id=? AND chunk_idx=?", (sid, cidx)
                ).fetchone()
                doc_cache[key] = r["doc"] if r else ""
            doc = doc_cache[key]

            if sid not in best or score > best[sid][0]:
                best[sid] = (float(score), cidx, doc)
    return best


def _bm25_scores(query, conn, k=30):
    """FTS5 BM25. Returns {story_id: (score, chunk_idx, doc)}. Higher is better."""
    safe = " ".join(t for t in query.split() if t.isalnum() or "-" in t)
    if not safe:
        return {}

    try:
        rows = conn.execute(
            """
            SELECT chunks.story_id, bm25(chunks_fts) AS score,
                   chunks.chunk_idx, chunks.doc
            FROM chunks_fts
            JOIN chunks ON chunks.rowid = chunks_fts.rowid
            WHERE chunks_fts MATCH ?
            ORDER BY score
            LIMIT ?
            """,
            (safe, k),
        ).fetchall()
    except Exception as e:
        log.warning("FTS query failed (%s); returning empty BM25", e)
        return {}

    best = {}
    for r in rows:
        s = -float(r["score"])  # bm25() is lower-is-better; flip
        sid = r["story_id"]
        if sid not in best or s > best[sid][0]:
            best[sid] = (s, r["chunk_idx"], r["doc"])
    return best


# ---------------------------------------------------------------- fusion

def _fuse(vec, bm, pool):
    """Reciprocal Rank Fusion with rank-normalized relevance.

    Returns:
        candidate_ids : ranked story ids (len <= pool)
        relevance     : {sid: float in [0, 1]}   <- scale-free, safe for MMR
        payload       : {sid: (raw_score, chunk_idx, doc)}
    """
    rrf = {}

    for r, sid in enumerate(sorted(vec, key=lambda s: vec[s][0], reverse=True)):
        rrf[sid] = rrf.get(sid, 0.0) + 1.0 / (RRF_K + r + 1)

    for r, sid in enumerate(sorted(bm, key=lambda s: bm[s][0], reverse=True)):
        rrf[sid] = rrf.get(sid, 0.0) + 1.0 / (RRF_K + r + 1)

    if not rrf:
        return [], {}, {}

    candidate_ids = sorted(rrf, key=rrf.get, reverse=True)[:pool]
    max_rrf = max(rrf[s] for s in candidate_ids) or 1.0
    relevance = {sid: rrf[sid] / max_rrf for sid in candidate_ids}

    # Prefer the vector hit's passage when both sources agree (it is the semantic match);
    # otherwise fall back to the BM25 passage.
    payload = {}
    for sid in candidate_ids:
        payload[sid] = vec[sid] if sid in vec else bm[sid]

    return candidate_ids, relevance, payload


# ---------------------------------------------------------------- MMR

def _mmr_rerank(qvec_np, candidate_ids, relevance, payload, k, lambda_):
    """Maximal Marginal Relevance over the MATCHED chunk of each story.

    score = lambda * cos(query, d)  -  (1 - lambda) * max_selected cos(d, s)
    """
    if not candidate_ids:
        return []

    all_vecs = state.get("all_vectors")
    pair_to_row = state.get("pair_to_row", {})

    # If we cannot resolve vectors, fall back to pure relevance ordering.
    if all_vecs is None or not pair_to_row:
        return sorted(candidate_ids, key=lambda s: relevance[s], reverse=True)[:k]

    # Resolve each candidate's MATCHED passage vector (not chunk 0).
    cand_vec = {}
    for sid in candidate_ids:
        _, cidx, _ = payload[sid]
        row = pair_to_row.get((sid, cidx))
        cand_vec[sid] = all_vecs[row] if row is not None else None

    selected, remaining = [], list(candidate_ids)

    while remaining and len(selected) < k:
        best_id, best_score = None, -1e9

        for sid in remaining:
            v = cand_vec[sid]
            # true query relevance when a vector exists, else the fusion score
            qsim = float(np.dot(qvec_np, v)) if v is not None else relevance[sid]

            if selected and v is not None:
                div = max(
                    float(np.dot(v, cand_vec[s]))
                    for s in selected
                    if cand_vec[s] is not None
                )
            else:
                div = 0.0

            score = lambda_ * qsim - (1.0 - lambda_) * div
            if score > best_score:
                best_score, best_id = score, sid

        if best_id is None:
            break
        selected.append(best_id)
        remaining.remove(best_id)

    return selected


# ---------------------------------------------------------------- public API

def hybrid_search(query, k=5, pool=DEFAULT_POOL):
    """Hybrid retrieval: FAISS + BM25 -> RRF -> MMR -> top-k."""
    qvec = _encode(query)

    with get_db() as conn:
        vec = {} if RETRIEVAL_MODE == "bm25" else _vector_search(qvec, pool)
        bm = {} if RETRIEVAL_MODE == "vector" else _bm25_scores(query, conn, pool)

    candidate_ids, relevance, payload = _fuse(vec, bm, pool)
    if not candidate_ids:
        return []

    top_ids = _mmr_rerank(qvec[0], candidate_ids, relevance, payload, k, MMR_LAMBDA)

    with get_db() as conn:
        rows = get_story_rows(conn, top_ids)

    all_vecs = state.get("all_vectors")
    pair_to_row = state.get("pair_to_row", {})

    hits = []
    for sid in top_ids:
        if sid not in rows:
            continue
        _, cidx, doc = payload[sid]
        hit = to_hit(rows[sid], relevance[sid], cidx, doc)
        row = pair_to_row.get((sid, cidx))
        if all_vecs is not None and row is not None:
            hit["vector_similarity"] = round(float(np.dot(qvec[0], all_vecs[row])), 3)
        else:
            hit["vector_similarity"] = None
        # similarity is a normalized rank score in [0, 1] -- consistent across modes
        hits.append(hit)
    return hits
