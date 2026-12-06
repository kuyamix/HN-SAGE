# src/api/routes.py
import io
import ipaddress
import json
import logging
import socket
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import StreamingResponse
from pypdf import PdfReader

from src.api.auth import current_user
from src.config import LLM_MODEL, LLM_PROVIDER, OLLAMA_MODEL, RETRIEVAL_MODE
from src.core import llm, retrieval
from src.core.quotas import LIMITS, check_quota, record_usage, snapshot
from src.db import get_db

router = APIRouter()
log = logging.getLogger("api.routes")

BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Upgrade-Insecure-Requests": "1",
}

# Hosts that must never be fetched server-side (SSRF).
_BLOCKED_HOSTS = {"localhost", "metadata", "metadata.google.internal"}


def _guard_url(url: str) -> None:
    """Reject non-HTTP schemes and hosts resolving to private address space."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise HTTPException(status_code=400, detail="Only http and https URLs can be summarized.")

    host = (parsed.hostname or "").lower()
    if not host or host in _BLOCKED_HOSTS:
        raise HTTPException(status_code=400, detail="That host is not allowed.")

    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror:
        raise HTTPException(status_code=400, detail="Could not resolve that host.")

    for info in infos:
        try:
            ip = ipaddress.ip_address(info[4][0])
        except ValueError:
            continue
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            raise HTTPException(status_code=400, detail="That host resolves to a private address.")


def _fetch_url(url: str):
    try:
        from curl_cffi import requests as cffi

        return cffi.get(url, impersonate="chrome", timeout=25, allow_redirects=True)
    except ImportError:
        return requests.get(url, headers=BROWSER_HEADERS, timeout=25, allow_redirects=True)


# ---------------------------------------------------------------- health

@router.get("/health")
def health():
    with get_db() as conn:
        n_docs = conn.execute("SELECT COUNT(*) FROM stories").fetchone()[0]
        n_chunks = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
        rows = conn.execute(
            "SELECT source_id, COUNT(*) AS c FROM stories GROUP BY source_id"
        ).fetchall()

    source_counts = {r["source_id"]: r["c"] for r in rows}
    active_model = OLLAMA_MODEL if LLM_PROVIDER == "ollama" else LLM_MODEL

    # The index is loaded lazily and can legitimately be absent (empty volume,
    # failed bootstrap). Reporting 0 keeps the container healthy so the hourly
    # loop can recover, instead of failing the healthcheck and crash-looping.
    index = retrieval.state.get("index")

    return {
        "ok": True,
        "mode": RETRIEVAL_MODE,
        "vectors": index.ntotal if index is not None else 0,
        "story_rows": n_docs,
        "chunk_rows": n_chunks,
        "llm_model": f"{LLM_PROVIDER}/{active_model}",
        "source_counts": source_counts,
        "limits": LIMITS,
    }


# ---------------------------------------------------------------- quota

@router.get("/api/quota")
def quota(request: Request):
    username = current_user(request)
    if not username:
        raise HTTPException(status_code=401, detail="Not authenticated")

    with get_db() as conn:
        ask_series = conn.execute(
            "SELECT COUNT(*) AS c FROM usage_events "
            "WHERE username = ? AND created_at >= strftime('%s','now','-23 hours')",
            (username,),
        ).fetchone()

    data = snapshot(username)
    data["recent_hourly_activity"] = ask_series["c"] if ask_series else 0
    return data


# ---------------------------------------------------------------- stories

@router.get("/stories")
def get_stories(limit: int = Query(100, ge=1, le=200)):
    with get_db() as conn:
        half = max(limit // 2, 1)

        hn_rows = conn.execute(
            "SELECT * FROM stories WHERE source_id = 'hn' ORDER BY time DESC LIMIT ?",
            (half,),
        ).fetchall()

        lobsters_rows = conn.execute(
            "SELECT * FROM stories WHERE source_id = 'lobsters' ORDER BY time DESC LIMIT ?",
            (half,),
        ).fetchall()

        all_rows = list(hn_rows) + list(lobsters_rows)
        all_rows.sort(key=lambda r: r["time"] or 0, reverse=True)

    out = []
    for r in all_rows:
        try:
            comments = json.loads(r["comments_json"] or "[]")
        except (TypeError, ValueError):
            comments = []
        out.append(
            {
                "id": r["id"],
                "source": r["source_id"],
                "title": r["title"],
                "url": r["url"],
                "by": r["by"],
                "score": r["score"],
                "descendants": r["descendants"],
                "time": r["time"],
                "text": r["text"],
                "comments": comments,
            }
        )
    return out


# ---------------------------------------------------------------- retrieval

@router.get("/search")
def search(q: str = Query(..., min_length=1), k: int = Query(10, ge=1, le=30)):
    return retrieval.hybrid_search(q, k=k)


@router.get("/ask/stream")
def ask_stream(request: Request, q: str = Query(..., min_length=1), k: int = Query(8, ge=1, le=30)):
    username = current_user(request)
    if not username:
        raise HTTPException(status_code=401, detail="Not authenticated")

    # Quota is checked before any embedding or generation work happens.
    check_quota(username, "ask")
    record_usage(username, "ask")

    hits = retrieval.hybrid_search(q, k=k)
    return StreamingResponse(
        llm.stream_llm_response(q, hits), media_type="application/x-ndjson"
    )


# ---------------------------------------------------------------- summarizer

@router.get("/summarize")
def summarize_url(request: Request, url: str):
    username = current_user(request)
    if not username:
        raise HTTPException(status_code=401, detail="Not authenticated")

    _guard_url(url)

    check_quota(username, "summarize")
    record_usage(username, "summarize")

    try:
        res = _fetch_url(url)

        if res.status_code >= 400:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"The site refused the request (HTTP {res.status_code}). "
                    "Some publishers block automated access. Try a different URL, "
                    "or paste the article text into the Ask AI box instead."
                ),
            )

        content_type = (res.headers.get("Content-Type") or "").lower()
        is_pdf = url.lower().split("?")[0].endswith(".pdf") or "application/pdf" in content_type

        if is_pdf:
            try:
                reader = PdfReader(io.BytesIO(res.content))
                text = "".join(
                    (page.extract_text() or "") + "\n" for page in reader.pages[:10]
                )
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Failed to parse PDF: {e}")
        else:
            soup = BeautifulSoup(res.content, "html.parser")
            for element in soup(["script", "style", "nav", "header", "footer", "aside"]):
                element.decompose()
            text = soup.get_text(separator=" ", strip=True)

        text = text[:15000]

        if not text.strip():
            raise HTTPException(
                status_code=400,
                detail=(
                    "The page loaded but contained no readable text. It may be "
                    "rendered entirely by JavaScript or sit behind a paywall."
                ),
            )

        prompt = (
            "Summarize the following article in 3-5 bullet points. "
            f"Focus on the core message and key takeaways:\n\n{text}"
        )
        return StreamingResponse(
            llm.stream_llm_response(prompt, []), media_type="application/x-ndjson"
        )

    except HTTPException:
        raise
    except Exception as e:
        log.warning("Summarize failed for %s: %s", url, e)
        raise HTTPException(status_code=400, detail=f"Failed to fetch URL: {e}")


# ---------------------------------------------------------------- analytics

@router.get("/analytics")
def analytics(limit: int = Query(15, ge=1, le=100), source: str | None = None):
    with get_db() as conn:
        source_counts = conn.execute("""
            SELECT ds.source_name, COUNT(*) AS count
            FROM dw_fact_stories f
            JOIN dw_dim_source ds ON f.source_key = ds.source_key
            GROUP BY ds.source_name
        """).fetchall()

        top_authors = conn.execute("""
            SELECT da.username, SUM(f.score) AS total_score, COUNT(*) AS stories
            FROM dw_fact_stories f
            JOIN dw_dim_author da ON f.author_key = da.author_key
            GROUP BY da.username
            ORDER BY total_score DESC
            LIMIT 5
        """).fetchall()

        fact_query = """
            SELECT f.story_id, f.title, f.score, f.num_comments,
                   da.username, ds.source_name, dt.year, dt.month, dt.day
            FROM dw_fact_stories f
            JOIN dw_dim_author da ON f.author_key = da.author_key
            JOIN dw_dim_source ds ON f.source_key = ds.source_key
            JOIN dw_dim_time dt ON f.time_key = dt.time_key
        """
        params: list = []

        if source:
            fact_query += " WHERE ds.source_name = ?"
            params.append(source)

        fact_query += " ORDER BY dt.year DESC, dt.month DESC, dt.day DESC, f.score DESC LIMIT ?"
        params.append(limit)

        recent_facts = conn.execute(fact_query, params).fetchall()

    return {
        "sources": [dict(r) for r in source_counts],
        "top_authors": [dict(r) for r in top_authors],
        "recent_facts": [dict(r) for r in recent_facts],
    }
