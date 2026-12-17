"""Unit and integration tests for HN-Sage.

Run from the repository root:
    python -m pytest tests -v
"""
import numpy as np
import pytest
from fastapi import HTTPException


# =====================================================================
# Unit tests
# =====================================================================

def test_migrations_create_expected_schema(database):
    from src.db import get_db

    with get_db() as conn:
        version = conn.execute("PRAGMA user_version").fetchone()[0]
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }

    assert version == 8
    for expected in ("stories", "chunks", "chunk_vectors", "users", "invites",
                     "invite_requests", "usage_events", "dw_fact_stories",
                     "dw_dim_source", "dw_dim_author", "dw_dim_time",
                     "dw_etl_runs"):
        assert expected in tables, f"missing table {expected}"


def test_bm25_matches_keyword(corpus):
    from src.core.retrieval import _bm25_scores
    from src.db import get_db

    with get_db() as conn:
        hits = _bm25_scores("rust", conn, k=5)

    assert "hn:1" in hits, hits
    assert "hn:2" not in hits


def test_rrf_prefers_documents_in_both_rankings():
    from src.core.retrieval import _fuse

    vec = {"a": (0.90, 0, "doc a"), "b": (0.85, 0, "doc b")}
    bm = {"b": (18.4, 0, "doc b"), "c": (6.1, 0, "doc c")}

    candidates, relevance, payload = _fuse(vec, bm, pool=10)

    assert candidates[0] == "b", "document present in both rankings should rank first"
    assert set(candidates) == {"a", "b", "c"}
    assert all(0.0 <= value <= 1.0 for value in relevance.values())
    assert payload["b"] == vec["b"], "vector payload preferred when both agree"


def test_mmr_returns_k_distinct_ids():
    from src.core.retrieval import _mmr_rerank

    candidates = ["a", "b", "c", "d"]
    relevance = {"a": 1.0, "b": 0.8, "c": 0.6, "d": 0.4}
    payload = {sid: (relevance[sid], 0, f"doc {sid}") for sid in candidates}

    selected = _mmr_rerank(
        np.zeros(384, dtype="float32"), candidates, relevance, payload, k=3, lambda_=0.7
    )

    assert len(selected) == 3
    assert len(set(selected)) == 3
    assert set(selected).issubset(set(candidates))


def test_chunk_doc_splits_title_and_comments():
    from src.ingest.orchestrator import chunk_doc
    from src.ingest.sources.base import RawComment, RawDoc

    doc = RawDoc(
        source_id="hn",
        native_id="99",
        kind="story",
        title="Test title",
        text="Story body",
        comments=[
            RawComment(id="1", parent_id=None, by="alice", text="first comment"),
            RawComment(id="2", parent_id="1", by="bob", text="reply", depth=1),
        ],
    )

    chunks = chunk_doc(doc)

    assert len(chunks) == 3
    assert chunks[0]["chunk_idx"] == 0
    assert chunks[0]["chunk_kind"] == "title"
    assert chunks[0]["doc"].startswith("Title: Test title")
    assert [c["chunk_idx"] for c in chunks] == [0, 1, 2]
    assert all(c["doc_id"] == "hn:99" for c in chunks)


def test_doc_hash_is_stable_and_content_sensitive():
    from src.ingest.orchestrator import doc_hash

    first = doc_hash("same content")
    assert first == doc_hash("same content")
    assert first != doc_hash("same content!")
    assert len(first) == 64


def test_html_to_text_strips_markup():
    from src.ingest.orchestrator import html_to_text

    assert html_to_text("<p>Hello <b>world</b></p>") == "Hello world"
    assert html_to_text("") == ""
    # Block-level elements must not run words together.
    assert html_to_text("<div>a</div><div>b</div>") == "a b"
    assert html_to_text("line one<br>line two") == "line one line two"


def test_password_hashing_roundtrip():
    from src.api.auth import pwd_context

    hashed = pwd_context.hash("correct horse battery staple")

    assert pwd_context.verify("correct horse battery staple", hashed)
    assert not pwd_context.verify("wrong password", hashed)
    assert hashed.startswith("$2"), "bcrypt hashes start with $2"


def test_invite_can_only_be_consumed_once():
    from src.api.auth import _consume_invite
    from src.db import get_db

    with get_db() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO invites (token, created_by, created_at) "
            "VALUES ('invite-unit-test', 'admin', 1700000000)"
        )
        first = _consume_invite(conn, "invite-unit-test", "alice")
        second = _consume_invite(conn, "invite-unit-test", "bob")

    assert first is True
    assert second is False


def test_quota_blocks_members_but_not_admins(corpus):
    from src.core.quotas import check_quota, record_usage
    from src.db import get_db

    # Independent accounts, so this never depends on the lifespan having seeded
    # the real administrator.
    with get_db() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO users (username, password_hash, created_at, role) "
            "VALUES ('admin-test', 'placeholder', 1700000000, 'admin')"
        )
        conn.execute(
            "INSERT OR REPLACE INTO users (username, password_hash, created_at, role) "
            "VALUES ('member-test', 'placeholder', 1700000000, 'member')"
        )

    for _ in range(3):
        record_usage("admin-test", "ask")
        record_usage("member-test", "ask")

    check_quota("admin-test", "ask")  # administrators are exempt

    with pytest.raises(HTTPException) as excinfo:
        check_quota("member-test", "ask")

    assert excinfo.value.status_code == 429


def test_etl_validation_rejects_bad_rows():
    from src.scripts.etl import validate

    good = {
        "id": "hn:1", "title": "Valid", "time": 1700000000,
    }
    rows = [
        good,
        {"id": "hn:2", "title": "No timestamp", "time": 0},
        {"id": "hn:3", "title": "", "time": 1700000000},
        {"id": "hn:1", "title": "Duplicate id", "time": 1700000000},
        {"id": None, "title": "No id", "time": 1700000000},
    ]

    valid, rejects = validate(rows)

    assert len(valid) == 1
    assert valid[0]["id"] == "hn:1"

    reasons = sorted(reason for _, reason in rejects)
    assert reasons == [
        "duplicate id",
        "missing id",
        "missing timestamp",
        "missing title",
    ]


# =====================================================================
# Integration tests
# =====================================================================

def test_health_reports_ready_state(client):
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["story_rows"] >= 3
    assert body["vectors"] == 3
    assert "llm_model" in body
    assert set(body["source_counts"]) == {"hn", "lobsters"}


def test_root_redirects_anonymous_visitors(anon_client):
    response = anon_client.get("/", follow_redirects=False)

    assert response.status_code in (302, 303, 307)
    assert response.headers.get("location", "").endswith("/login")


def test_login_grants_access_to_protected_page(client):
    denied = client.get("/", follow_redirects=False)
    assert denied.status_code in (302, 303, 307)

    login = client.post(
        "/login",
        data={"username": "admin", "password": "test-admin-password"},
        follow_redirects=False,
    )
    assert login.status_code == 303
    assert "session_token" in client.cookies

    allowed = client.get("/")
    assert allowed.status_code == 200
    assert "HN-Sage" in allowed.text


def test_search_returns_scored_hits(client):
    response = client.get("/search", params={"q": "rust memory safety", "k": 3})

    assert response.status_code == 200
    hits = response.json()
    assert isinstance(hits, list) and hits
    first = hits[0]
    for field in ("id", "title", "url", "similarity", "matched_doc", "source"):
        assert field in first
    assert 0.0 <= first["similarity"] <= 1.0


def test_stories_endpoint_returns_rows(client):
    response = client.get("/stories", params={"limit": 10})

    assert response.status_code == 200
    stories = response.json()
    assert len(stories) >= 3
    assert {"id", "source", "title", "score"} <= set(stories[0])


def test_ask_stream_requires_authentication(anon_client):
    response = anon_client.get(
        "/ask/stream", params={"q": "anything"}, follow_redirects=False
    )

    assert response.status_code == 401


def test_etl_populates_warehouse_and_audits(corpus):
    from src.db import get_db
    from src.scripts.etl import run_etl

    summary = run_etl()

    with get_db() as conn:
        facts = conn.execute("SELECT COUNT(*) FROM dw_fact_stories").fetchone()[0]
        sources = conn.execute("SELECT COUNT(*) FROM dw_dim_source").fetchone()[0]
        authors = conn.execute("SELECT COUNT(*) FROM dw_dim_author").fetchone()[0]
        runs = conn.execute("SELECT COUNT(*) FROM dw_etl_runs").fetchone()[0]
        last = conn.execute(
            "SELECT stories_read, facts_written, rejected FROM dw_etl_runs "
            "ORDER BY id DESC LIMIT 1"
        ).fetchone()

    assert summary["stories_read"] == 3
    assert summary["rejected"] == 0
    assert summary["orphans"] == 0
    assert facts == 3
    assert sources == 2
    assert authors == 3
    assert runs >= 1
    assert last["stories_read"] == 3
    assert last["facts_written"] == 3
    assert last["rejected"] == 0


# =====================================================================
# Sufficiency gate tests
# =====================================================================

def test_sufficiency_gate_disabled_allows(monkeypatch):
    from src.core import llm
    monkeypatch.setattr(llm, "MIN_TOP_SIMILARITY", 0)
    assert llm._is_sufficient([]) is True
    assert llm._is_sufficient([{"vector_similarity": 0.1}]) is True


def test_sufficiency_gate_rejects_no_hits_or_missing_score(monkeypatch):
    from src.core import llm
    monkeypatch.setattr(llm, "MIN_TOP_SIMILARITY", 0.40)
    assert llm._is_sufficient([]) is False
    assert llm._is_sufficient([{"vector_similarity": None}]) is False


def test_sufficiency_gate_threshold(monkeypatch):
    from src.core import llm
    monkeypatch.setattr(llm, "MIN_TOP_SIMILARITY", 0.40)
    assert llm._is_sufficient([{"vector_similarity": 0.399}]) is False
    assert llm._is_sufficient([{"vector_similarity": 0.40}]) is True
    assert llm._is_sufficient([{"vector_similarity": 0.9}]) is True
