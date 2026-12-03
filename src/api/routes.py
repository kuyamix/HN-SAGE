# src/api/routes.py
from fastapi import APIRouter, Query, HTTPException
from fastapi.responses import StreamingResponse
import json
import io
import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader
from src.core import retrieval, llm
from src.config import RETRIEVAL_MODE, OLLAMA_MODEL, LLM_MODEL, LLM_PROVIDER
from src.db import get_db

router = APIRouter()


@router.get("/health")
def health():
    with get_db() as conn:
        n_docs = conn.execute("SELECT COUNT(*) FROM stories").fetchone()[0]
        n_chunks = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]

    active_model = OLLAMA_MODEL if LLM_PROVIDER == "ollama" else LLM_MODEL
    return {
        "ok": True,
        "mode": RETRIEVAL_MODE,
        "vectors": retrieval.state["index"].ntotal,
        "story_rows": n_docs,
        "chunk_rows": n_chunks,
        "llm_model": f"{LLM_PROVIDER}/{active_model}",
    }


@router.get("/live")
def get_live_stories():
    """Fetch the absolute latest stories directly from Hacker News."""
    try:
        res = requests.get("https://hacker-news.firebaseio.com/v0/topstories.json", timeout=10)
        res.raise_for_status()
        top_ids = res.json()[:15]

        stories = []
        for item_id in top_ids:
            try:
                item_res = requests.get(
                    f"https://hacker-news.firebaseio.com/v0/item/{item_id}.json", timeout=5
                )
                item = item_res.json()
                if item and item.get("title"):
                    stories.append({
                        "id": f"hn:{item['id']}",
                        "source": "hn",
                        "title": item.get("title"),
                        "url": item.get("url", ""),
                        "by": item.get("by"),
                        "score": item.get("score", 0),
                        "descendants": item.get("descendants", 0),
                        "time": item.get("time", 0),
                        "text": item.get("text", ""),
                        "comments": [],
                    })
            except Exception:
                continue
        return stories
    except Exception as e:
        return {"error": str(e)}


@router.get("/stories")
def get_stories(limit: int = 50):
    """Fetch a balanced mix of stories from all sources (HN + Lobsters)."""
    with get_db() as conn:
        half_limit = limit // 2

        hn_rows = conn.execute(
            "SELECT * FROM stories WHERE source_id = 'hn' ORDER BY time DESC LIMIT ?",
            (half_limit,),
        ).fetchall()

        lobsters_rows = conn.execute(
            "SELECT * FROM stories WHERE source_id = 'lobsters' ORDER BY time DESC LIMIT ?",
            (half_limit,),
        ).fetchall()

        all_rows = list(hn_rows) + list(lobsters_rows)
        all_rows.sort(key=lambda r: r["time"] or 0, reverse=True)

        stories = []
        for r in all_rows:
            stories.append({
                "id": r["id"],
                "source": r["source_id"],
                "title": r["title"],
                "url": r["url"],
                "by": r["by"],
                "score": r["score"],
                "descendants": r["descendants"],
                "time": r["time"],
                "text": r["text"],
                "comments": json.loads(r["comments_json"] or "[]"),
            })
        return stories


@router.get("/search")
def search(q: str, k: int = Query(10, ge=1, le=30)):
    return retrieval.hybrid_search(q, k=k)


@router.get("/ask/stream")
def ask_stream(q: str, k: int = Query(8, ge=1, le=30)):
    hits = retrieval.hybrid_search(q, k=k)
    return StreamingResponse(
        llm.stream_llm_response(q, hits), media_type="application/x-ndjson"
    )


@router.get("/summarize")
def summarize_url(url: str):
    """Fetch a URL (HTML or PDF) and stream an AI summary."""
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        res = requests.get(url, headers=headers, timeout=20)
        res.raise_for_status()

        content_type = (res.headers.get("Content-Type") or "").lower()
        is_pdf = url.lower().split("?")[0].endswith(".pdf") or "application/pdf" in content_type

        text = ""

        if is_pdf:
            try:
                reader = PdfReader(io.BytesIO(res.content))
                # Cap at 10 pages to keep the context window manageable
                for page in reader.pages[:10]:
                    extracted = page.extract_text() or ""
                    if extracted.strip():
                        text += extracted + "\n"
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Failed to parse PDF: {str(e)}")
        else:
            soup = BeautifulSoup(res.content, "html.parser")
            for element in soup(["script", "style", "nav", "header", "footer", "aside"]):
                element.decompose()
            text = soup.get_text(separator=" ", strip=True)

        # Hard cap so we never blow past the model's context window
        text = text[:15000]

        if not text.strip():
            raise HTTPException(
                status_code=400,
                detail="Could not extract readable text from this URL.",
            )

        prompt = (
            "Summarize the following article in 3-5 bullet points. "
            "Focus on the core message and key takeaways:\n\n"
            f"{text}"
        )
        hits = []  # No database context for on-demand summarization

        return StreamingResponse(
            llm.stream_llm_response(prompt, hits), media_type="application/x-ndjson"
        )

    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=400, detail=f"Failed to fetch URL: {str(e)}")


@router.get("/analytics")
def analytics(limit: int = 15, source: str = None):
    """Analytics endpoint querying the Data Warehouse with dynamic filtering."""
    with get_db() as conn:
        source_counts = conn.execute("""
            SELECT ds.source_name, COUNT(*) as count
            FROM dw_fact_stories f
            JOIN dw_dim_source ds ON f.source_key = ds.source_key
            GROUP BY ds.source_name
        """).fetchall()

        top_authors = conn.execute("""
            SELECT da.username, SUM(f.score) as total_score, COUNT(*) as stories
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
        params = []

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
