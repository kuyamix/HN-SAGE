```markdown
# Project Proposal

**Project Title:** HN-Sage — Multi-Source, Provider-Agnostic Retrieval-Augmented Generation System

**Course:** ICS 106 · SIA · ADS · FSWD — Integrated IT Project

**Team:**
- **Ern Laurence Santos** — Project lead and primary developer
- **Archie Colinares** — Member (minor contribution)
- **Herald Lisondra** — Member (minor contribution)

**Repository:** https://github.com/kuyamix/HN-SAGE

**Date:** ____________________

---

## 1. Problem Statement

Technical knowledge is shared continuously through discussions on **Hacker News** and
**Lobsters**, but that knowledge is fragmented across two platforms, stored in long
comment threads, and difficult to search by meaning. Keyword search fails when users
phrase questions differently from the original discussion, while general-purpose LLMs
can answer confidently without evidence and cannot point to the discussions the answer
came from.

## 2. Project Objectives

1. Integrate discussion data from two heterogeneous external sources (Hacker News and
   Lobsters) into one searchable knowledge base using the Adapter Pattern.
2. Implement hybrid information retrieval combining dense vector search and keyword
   search, fused into a single ranking.
3. Build a retrieval-augmented generation (RAG) pipeline that answers questions from
   the indexed discussions and cites the sources used.
4. Design an operational database and a star-schema data warehouse populated by an
   executable ETL pipeline with validation and an audit trail.
5. Deliver a full-stack, secured web application with authentication, an invitation
   workflow, per-account AI usage quotas, an administrative panel, and an analytics
   dashboard.
6. Evaluate the system: automated tests, retrieval benchmark, AI answer-quality
   evaluation, and load testing under multiple concurrency levels.

## 3. Target Users

- **Learners and developers** researching technical topics who want answers grounded
  in real community discussions rather than unsourced model output.
- **Community administrators/operators** who manage access (invites, roles), control AI
  usage costs, and monitor corpus analytics.

## 4. Scope

**In scope:** multi-source ingestion; hybrid semantic + keyword search; Ask AI with
citations; article summarization; invite-gated registration; quotas and admin panel;
warehouse ETL; analytics dashboard; deployment as a public web service.

**Out of scope:** native mobile or desktop applications; fine-tuning or self-hosting a
large language model; real-time feeds; horizontal multi-replica scaling of the database.

## 5. Proposed Core Workflow

1. A visitor requests access at `/request-invite`.
2. An administrator reviews the request in `/admin` and approves it; a single-use invite
   bound to the requester's email is issued.
3. The invitee registers, signs in with a signed HTTP-only session cookie, and lands on
   the feed.
4. The user filters by source (Hacker News / Lobsters) and searches (keyword or
   semantic) or asks a question.
5. For **Ask AI**, the system retrieves relevant passages, sends them with the question
   to the LLM, and streams an answer with numbered citations and source links.
6. AI calls are metered against a per-account daily quota; administrators monitor usage
   and warehouse analytics.

## 6. Proposed Technical Components

| Layer | Component | Primary Discipline |
|---|---|---|
| Frontend | HTML/CSS/JavaScript client, Chart.js analytics, streaming UI | FSWD |
| Backend API | FastAPI routes for feed, search, Ask AI, summarize, analytics, admin | FSWD / SIA |
| Operational DB | SQLite (versioned migrations): stories, chunks, chunk_vectors, users, invites, invite_requests, usage_events | FSWD / ADS |
| Data integration | Source adapters for Hacker News Firebase API and Lobsters JSON API; ingestion orchestrator | SIA |
| Retrieval | Sentence Transformer `all-MiniLM-L6-v2` embeddings in a FAISS index; SQLite FTS5 BM25; Reciprocal Rank Fusion; Maximal Marginal Relevance | ADS |
| AI generation | Provider-agnostic LLM interface (local Ollama or OpenAI-compatible API such as DeepSeek); NDJSON streaming; citation-constrained prompt | ICS 106 / ADS |
| Data warehouse | Star schema (`dw_fact_stories` + `dw_dim_source`, `dw_dim_author`, `dw_dim_time`); ETL with validation, orphan check and `dw_etl_runs` audit | SIA / ADS |
| Analytics | SQL aggregates over the star schema; source mix, engagement concentration, author concentration, temporal distribution | ADS |
| Security | bcrypt password hashing, signed session cookies, invite-gated registration, quotas, per-IP rate limiting, SSRF guard on URL summarization | FSWD |
| Evaluation | `pytest` unit/integration suite; retrieval ablation; AI answer-quality evaluation; load test | all |

## 7. Data Availability

- **Hacker News:** public Firebase API (`topstories`, `item`) — no authentication or API
  key required.
- **Lobsters:** public JSON endpoints (`hottest.json`, `/s/<id>.json`) — no
  authentication required.
- Content is public discussion data; no personal information is collected from these
  platforms. Source URLs are retained and linked back to the original discussions.

## 8. Feasibility

| Aspect | Assessment |
|---|---|
| Technical | Mature open-source libraries cover every component (FastAPI, SQLite FTS5, FAISS, sentence-transformers). CPU embeddings are sufficient for a corpus of ~1,000 stories; generation is delegated to an LLM API. |
| Data | Both sources expose public, unauthenticated APIs. Expected corpus size is small (hundreds to a few thousand stories; tens of MB). |
| Schedule | Each component is independently testable; the application can be built incrementally across the project timeline. |
| Cost | Cloud LLM usage is low per request and bounded by per-account daily quotas and invite-only access; a CPU-only deployment keeps hosting memory small. |
| Risks & mitigations | API rate limits / changes → adapter boundary + pre-built seed snapshot; LLM hallucination → citation-constrained prompt + AI evaluation + refusal instruction; large model hosting infeasible → provider abstraction (Ollama locally / API in cloud); data loss on redeploy → validated persistent volume path. |

## 9. Initial Architecture

```text
        Browser (HTML/CSS/JS, Chart.js)
                      │  HTTP + session cookie
                      ▼
        FastAPI application (src/api)
        ├─ auth  : login, register, invite requests
        ├─ admin : users, invites, usage, ingest / ETL triggers
        └─ routes: /stories, /search, /ask/stream, /summarize, /analytics, /health
                      │
        ┌─────────────┼──────────────────────────┐
        ▼             ▼                          ▼
   Retrieval      LLM provider           SQLite operational DB
   (FAISS +       (Ollama / DeepSeek)    (stories, chunks, users, invites,
    FTS5 BM25     NDJSON stream           usage_events, warehouse + ETL audit)
    → RRF → MMR)
        ▲
        │ embeddings (all-MiniLM-L6-v2)
   Ingestion pipeline
   HN API / Lobsters API → adapters → orchestrator → chunks → FAISS + SQLite
                                                    └→ ETL → star-schema warehouse → analytics
```

## 10. Evaluation Plan

- **Automated tests:** at least five unit tests and three integration scenarios
  (schema, retrieval ranking, chunking, invites, quotas, ETL, auth, endpoints).
- **Retrieval benchmark:** 25-query golden set comparing vector-only, BM25-only and
  hybrid configurations (Recall@5, MRR).
- **AI answer-quality evaluation:** 10 questions including negative controls, repeated
  runs, scored for correctness, faithfulness, refusal and consistency.
- **Load testing:** three conditions (1, 5 and 20 concurrent clients) measuring
  throughput, latency percentiles and error rate.

## 11. Team Roles

| Member | Role |
|---|---|
| Ern Laurence Santos | Project lead; architecture, full-stack implementation, retrieval/AI pipeline, ETL and warehouse, deployment, testing, documentation |
| Archie Colinares | Minor contribution — requirements discussion; manual testing of the invite-request/registration flow |
| Herald Lisondra | Minor contribution — manual testing of search and Ask AI flows; documentation review |

