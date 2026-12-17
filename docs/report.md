# HN-Sage — Consolidated Technical Documentation

**Project:** HN-Sage — multi-source, provider-agnostic retrieval-augmented
generation over Hacker News and Lobsters.
**Course:** ICS 106 · SIA · ADS · FSWD — Integrated IT Project
**Repository:** https://github.com/kuyamix/HN-SAGE
**Live:** https://hn-sage-production.up.railway.app

This document is the consolidated report required by Deliverable 3. Implementation
detail lives in the repository; sections below cross-reference files rather than
duplicating them.

---

## 1. Requirements and execution paths

### 1.1 Functional requirements

| ID | Requirement | Implemented in |
|---|---|---|
| FR1 | Users request access; an administrator approves or rejects | `src/api/auth.py`, `src/api/admin.py` |
| FR2 | Approved requests mint a single-use invite bound to the requester's email | `admin.approve_request`, `auth.register` |
| FR3 | Registered users sign in with a signed HTTP-only session cookie | `src/api/auth.py` |
| FR4 | Hybrid search over indexed discussions returns ranked stories | `src/core/retrieval.py`, `/search` |
| FR5 | Ask AI streams a grounded answer with numbered citations | `src/core/llm.py`, `/ask/stream` |
| FR6 | A pasted article URL is fetched, extracted and summarised | `/summarize` |
| FR7 | Analytics dashboard renders warehouse aggregates | `/analytics`, `static/admin.html`, `static/app.js` |
| FR8 | Administrators manage invitees, roles and AI usage, and can trigger ingestion and ETL | `src/api/admin.py` |
| FR9 | AI calls are metered per account over a rolling 24 h window | `src/core/quotas.py` |
| FR10 | A pre-generation sufficiency gate refuses out-of-domain questions without calling the LLM | `src/core/llm.py`, `src/config.py`, `/health` |

### 1.2 Non-functional requirements

| ID | Requirement | Evidence |
|---|---|---|
| NFR1 | p95 search latency below 250 ms at expected load (5 clients) | **Not met** — `docs/load_test.md`: 257 ms overall, 314 ms for `/search` |
| NFR2 | No request failures at 20 concurrent clients | 0.0% error rate, `docs/load_test.md` |
| NFR3 | No credentials in version control | `.gitignore`, `.env.example`, `docs/evidence/secret_scan.txt` (0 matches) |
| NFR4 | State survives redeployment | volume at `/data`; `/health` row counts unchanged across redeploy, `docs/evidence/health.json` |
| NFR5 | Startup under 30 s with a warm model | 1.4 s from container start to `Retrieval ready` |

### 1.3 Execution paths

**A. New user (primary end-to-end scenario).**
`/request-invite` → request row written → administrator approves in `/admin` →
invite token minted and bound to the email → link delivered (SMTP or copied
manually) → `/register?invite=…` validates the token and email match → account
created with role `member` → session cookie issued → feed, search, Ask AI, quotas.

**B. Corpus maintenance.**
`/admin` → *Run ingestion now* → adapters fetch both sources → chunking →
embedding via the shared model → FAISS append and `chunk_vectors` mapping →
retrieval reload → *Rebuild warehouse* → ETL validates and loads the star schema.
Incremental ingestion can leave superseded vectors in FAISS; `python -m
src.scripts.prune_index` keeps only the latest vector per current chunk without
re-embedding, and `python -m src.scripts.prune_index` re-embeds from scratch via
`rebuild_index.py`.

**C. Answer generation.**
Query → embedding → FAISS top-k + FTS5/BM25 → RRF fusion → MMR selection →
**sufficiency gate** on the best matched-chunk cosine (`MIN_TOP_SIMILARITY`,
default 0.40) → if below threshold, refuse without an LLM call → prompt assembly
with numbered context → provider stream → NDJSON tokens plus a `source` event so
the UI can render citations.

---

## 2. Architecture and integration

Component relationships and data flows: `README.md` §§3, 5. The end-to-end path
above is the scenario demonstrated in the defence; the four disciplines meet in
one request: the frontend posts to a custom API, which uses the operational
database and vector index to build an LLM call, with the warehouse feeding a
separate analytical view. The sufficiency gate sits between retrieval and
generation, and `/health` exposes both corpus counts and the active threshold.

## 3. Build vs. Adopt

| Component | Decision | Justification |
|---|---|---|
| Retrieval fusion (RRF) and MMR selection | **Build** | The ranking behaviour is the project's contribution and must be measurable; no library exposes this exact combination. |
| Prompt construction and citation contract | **Build** | Output format drives the UI; must be controllable and testable. |
| Invite/approval workflow and quotas | **Build** | Project-specific business rules; no off-the-shelf fit without a larger platform. |
| Star schema, ETL and validation | **Build** | Small, specific, and auditable; an ETL tool would add deployment surface for one transformation. |
| Sufficiency gate | **Build** | It is the project's refusal policy; no library provides the same corpus-calibrated behaviour. |
| Web framework and server | **Adopt** | FastAPI/uvicorn — mature, typed, minimal; building would consume the schedule with no benefit. |
| Password hashing and session signing | **Adopt** | passlib + itsdangerous: security primitives should never be hand-rolled. |
| Vector index | **Adopt** | FAISS: exact search over 10⁴ vectors is trivial for it; writing an ANN index would be a project in itself. |
| Embedding model | **Adopt** | `all-MiniLM-L6-v2`: strong quality at 90 MB and CPU speed, no training data required. |
| Generative model | **Adopt (API)** | DeepSeek via an OpenAI-compatible interface; hosting a comparable model was infeasible. |
| Charts | **Adopt** | Chart.js — one CDN file versus a bespoke renderer. |
| HTML/PDF extraction | **Adopt** | BeautifulSoup + pypdf; extraction is incidental to the project's purpose. |

Security, reliability, flexibility and dependency risk were weighed in each row:
the adopted components are stable and replaceable at a single boundary (the
provider interface, the retrieval module), while the built components are the
ones whose behaviour the evaluation measures.

## 4. Code inspection record

Inspection covered the retrieval, ingestion, authentication and deployment paths.
Findings were recorded as tests where possible.

| # | Finding | Severity | Action | Status |
|---|---|---|---|---|
| 1 | `with get_db() as conn:` never closed the connection — one file handle leaked per request | High | `get_db()` converted to a real context manager that commits, rolls back and closes | Fixed |
| 2 | Ingestion constructed a second `SentenceTransformer` while retrieval held one (≈ +130 MB peak) | High | Single shared instance via `src/core/embedder.py` | Fixed |
| 3 | `verify_session_token` caught `BadTimeSignature` but not base `BadSignature`; a malformed cookie raised HTTP 500 | High | Catch `BadSignature`; unreadable tokens now redirect to login | Fixed |
| 4 | `/summarize` fetched arbitrary URLs, including private address space (SSRF) | High | Scheme allow-list and DNS resolution check rejecting private/loopback/link-local hosts | Fixed |
| 5 | `html_to_text` concatenated adjacent block elements ("end of para.Start of next") | Medium | Block tags emit a separating space; covered by `test_html_to_text_strips_markup` | Fixed |
| 6 | Config read raw environment values; surrounding quotes broke the database path | Medium | `_env()`/`_secret()` helpers strip quotes for non-secret values only | Fixed |
| 7 | Database directory was used without validation → opaque `unable to open database file` | Medium | Parent directory validated at startup with an actionable error | Fixed |
| 8 | `chunk_vectors` used `INSERT` rather than `INSERT OR REPLACE`; re-embedding accumulated orphan vectors | Medium | Documented as a limitation; `prune_index.py` removes superseded vectors without re-embedding; `rebuild_index.py` rebuilds cleanly | Mitigated |
| 9 | Hourly ingestion loop ran on every boot, changing corpus counts and cost | Low | `AUTO_INGEST` environment gate, default off in deployment | Fixed |
| 10 | passlib emitted a traceback against bcrypt ≥ 4.1 | Low | `bcrypt` pinned to 4.0.1 | Fixed |
| 11 | Chunks are committed to SQLite before FAISS is rewritten; interruption leaves them unsearchable | Low | Documented; deployment ships a pre-built index so runtime ingestion is not on the critical path | Accepted |
| 12 | A quota test assumed the lifespan had seeded the admin account | Low (test defect) | Test creates its own accounts | Fixed |
| 13 | Insecure fallback credentials (`ADMIN_PASSWORD`, `SESSION_SECRET`, deprecated `SECRET_API_KEY`) allowed the app to boot with predictable secrets | High | Fallbacks removed; `config.py` raises at startup if `ADMIN_PASSWORD` or `SESSION_SECRET` is missing/default; deprecated key removed | Fixed |
| 14 | Analytics dashboard displayed means and ranked authors by total score, contradicting the analytical findings | Medium | Backend computes medians and per-story median author scores (min 2 stories); frontend labels/displays them | Fixed |
| 15 | FAISS accumulated superseded vectors after incremental ingestion | Medium | Deployed index pruned 12,129 → 9,580 vectors (1 per chunk); `prune_index.py` added | Mitigated |
| 16 | Sufficiency gate defaulted to disabled (0), was not exposed in `/health`, and had no unit tests | Medium | Default 0.40; `/health` exposes `min_top_similarity`; 3 gate tests added | Fixed |

## 5. Testing results

| Area | Evidence | Result |
|---|---|---|
| Unit and integration tests | `tests/test_system.py`, `docs/evidence/pytest.txt` | **21 passed** — 14 unit, 7 integration (including 3 sufficiency-gate tests) |
| Retrieval evaluation | `src/scripts/eval.py`, `README.md` §6 | Hybrid 92.0% Recall@5 vs 88.0% vector-only; MRR 0.860 (benchmark on the 1,105-story snapshot) |
| Load testing | `docs/load_test.md` | 20.4 / 37.0 / 35.4 req/s at 1 / 5 / 20 clients; p95 79 → 257 → 1,063 ms; 0% errors; 5-client p95 257 ms misses the 250 ms target (not met) |
| AI answer quality | `docs/ai_evaluation.md`, `docs/ai_evaluation_after_gate.md`, `docs/ai_evaluation_after_prompt.md` | Before gate: correctness 0.79/2, faithfulness 0.36/2, refusal 2/6. After gate (0.40): 0.57/2, 0.93/2, refusal 6/6, consistency 9/10. After gate + prompt rewrite: 0.50/2, 0.79/2, 6/6 (negative result) |
| ETL validation | `dw_etl_runs`, `docs/evidence/etl_audit.txt` | Latest run (id 2): 1,399 read, 1,399 facts, 0 rejected, 0 orphaned rows, 28 ms. Earlier run (id 1): 1,299 read, 1,299 facts, 0 rejected, 40 ms |

The AI evaluation is the weakest area and is reported honestly. A pre-generation
sufficiency gate (`MIN_TOP_SIMILARITY=0.40`, calibrated with
`tools/calibrate_gate.py`) raised refusal accuracy from 2/6 to 6/6, consistency
from 8/10 to 9/10, and faithfulness from 0.36/2 to 0.93/2, while correctness
fell from 0.79/2 to 0.57/2 because some answerable questions (Q3, Q5) were
refused. The calibration shows overlapping score ranges (Q9 0.483 vs answerable
Q3 0.447 and Q5 0.421), so the gate cannot separate every case cleanly; Q9 is
refused by the model, not by the gate. A follow-up prompt rewrite did not
improve the result (correctness 0.50/2, faithfulness 0.79/2 on the same 20
generations) and is reported as a negative result; the gate-only configuration
remains the better measured setup. Remaining failures are mostly
corpus-coverage/retrieval issues (Q3, Q4, Q5 are not adequately covered by the
retrieved passages) and unverified citation–claim alignment.

## 6. ETL and analytical findings

ETL validation and warehouse results are in `docs/analytics.md`, summarised:

| Finding | Measurement |
|---|---|
| Source mix | Hacker News 88.9% of stories; Lobsters 11.1% and roughly one ninth of comments |
| Skew | Mean comments 3.8× the median on HN; top 10% of stories hold 56.9% of all comments |
| Author concentration | Top 10 authors hold 14.2% of points, five of them from a single submission |
| Temporal coverage | 18 distinct days, 5–164 stories/day, with partial-ingestion days at the end |

Decision taken: report medians rather than means; treat Lobsters as supplementary
until ingested at comparable depth; normalise author comparisons per story;
exclude partial-ingestion days from trend claims.

> These analytical figures were computed on the 1,115-story warehouse snapshot
> documented in `docs/analytics.md`. The deployed corpus has since grown to
> 1,399 stories (HN 1,241 / Lobsters 158) and the latest ETL run wrote 1,399
> facts; the index was pruned from 12,129 to 9,580 vectors (9,580 chunks). See
> `docs/evidence/etl_audit.txt` and `docs/evidence/health.json`. Re-run
> `tools/analytics_findings.py` to refresh the figures.

## 7. Security and privacy

Summarised from `README.md` §13: bcrypt with a 72-byte input cap; signed
HTTP-only cookies with `SameSite=Lax`; invite-gated registration with email
binding; per-account quotas with admin exemption; parameterised SQL throughout;
server-side validation of all inputs and query bounds; per-IP rate limiting on
authentication and invitation endpoints; SSRF guard on URL summarisation; secrets
in environment variables only, with `.env` git-ignored and `.env.example`
committed instead. Required secrets are validated at startup: the application
refuses to start if `ADMIN_PASSWORD` or `SESSION_SECRET` is missing or still the
insecure default, and no default credentials remain in source. The secret scan
of tracked files and Git history (`docs/evidence/secret_scan.txt`) found no
matches. Data is public discussion content; no personal data is collected beyond
an email address supplied for an invitation.

## 8. Standards and licensing

Python with consistent formatting, module-level docstrings and type hints on
public functions; SQL migrations are versioned and idempotent. Project source is
MIT (`LICENSE`); third-party components and data sources are attributed in
`ATTRIBUTIONS.md`. Generative-AI assistance was used for debugging and
documentation and every output was reviewed, tested and is understood by the
author.

## 9. Limitations

See `README.md` §14 and the evaluation documents. The most important remaining
limitations are:

1. **Threshold-based sufficiency gating.** `MIN_TOP_SIMILARITY=0.40` refuses
   clearly out-of-domain questions before generation, but calibration shows
   overlapping ranges (a negative at 0.483 vs answerable questions at 0.421 and
   0.447), so it cannot separate every case cleanly. In the post-gate run some
   answerable questions (Q3, Q5) were refused by the model, lowering correctness
   from 0.79 to 0.57 while refusal accuracy improved from 2/6 to 6/6.
2. **Corpus coverage and retrieval ranking.** Some evaluation questions (Q3
   database indexing advice, Q4 Kubernetes criticisms, Q5 remote work) do not
   have adequate supporting passages in the current corpus/retrieved set; answers
   can be partial or refused even when the question is labelled answerable. The
   retrieval benchmark was measured on a 1,105-story corpus, not the current
   1,399-story deployment.
3. **Citation–claim alignment is unverified.** The pipeline does not check that
   a cited passage supports the sentence it is attached to; post-generation
   citation validation is future work.
4. **Small evaluation sample.** The answer-quality evaluation uses 10 questions
   × 2 runs at temperature 0.2; differences between some runs are within noise.
5. **Index growth without automatic pruning.** Incremental ingestion can append
   superseded vectors. The deployed index was pruned from 12,129 to 9,580
   vectors (one per chunk), and `src/scripts/prune_index.py` exists, but pruning
   is manual.
6. **Single-writer deployment.** The operational store is a single SQLite file on
   one mounted volume, so the service cannot be horizontally scaled. The load
   test also missed its 250 ms five-client p95 target (257 ms), measured on one
   laptop with client and server co-located.

## 10. SDG contribution

Primary: **SDG 4 (Quality Education), target 4.4** — substantially increase the
number of people with relevant technical skills. HN-Sage lowers the cost of
finding specific, previously discussed engineering knowledge in public forums,
supporting self-directed learning. Secondary: **SDG 9, target 9.5** — strengthen
technological capabilities by demonstrating a reproducible pipeline (retrieval,
generation, warehousing, analytics) built entirely from open tools. The
contribution is indirect and educational; the application is not a decision
system and makes no claims to authoritative answers.

## 11. Individual contributions

| Member | Responsibilities | Evidence |
|---|---|---|
| **Ern Laurence Santos** | Project lead and primary developer — architecture; full-stack implementation (FastAPI backend, JavaScript/HTML/CSS frontend); operational database and migrations; ETL and star-schema warehouse; hybrid retrieval (FAISS + BM25, RRF, MMR); RAG pipeline and LLM integration; authentication, invite workflow and quotas; admin panel; analytics; automated tests, load-test and evaluation tooling; Railway deployment; project documentation. | Repository source (`src/`, `static/`, `migrations/`, `tests/`, `tools/`), `README.md`, `docs/` |
| **Archie Colinares** | Minor contribution — participated in early requirements discussion and manually tested the invite-request/registration flow on the deployed application, reporting issues for correction. | Manual verification of the `/request-invite` → admin approval → `/register?invite=…` flow |
| **Herald Lisondra** | Minor contribution — assisted with manual testing of the search and Ask AI flows and reviewed the documentation for clarity and typographical errors. | Manual verification of the search and Ask AI flows; documentation review |

Repository commits were authored by Ern Laurence Santos. Each member can
explain their actual contribution during the individual technical defense.

## 12. Evidence index

| Artifact | Path |
|---|---|
| Setup, configuration, deployment | `README.md` |
| Project proposal | `docs/project_proposal.md` |
| API contracts and error catalogue | `docs/api_contracts.md` |
| Demonstration script | `docs/demo.md` |
| Retrieval evaluation | `src/scripts/eval.py`, `README.md` §6 |
| Load and stress testing | `docs/load_test.md` |
| AI answer-quality evaluation | `docs/ai_evaluation.md`, `docs/ai_evaluation_after_gate.md`, `docs/ai_evaluation_after_prompt.md` |
| Warehouse analytics | `docs/analytics.md` |
| Automated tests | `tests/test_system.py` |
| Test run log | `docs/evidence/pytest.txt` |
| Live health snapshot | `docs/evidence/health.json`, `docs/evidence/health_meta.txt` |
| ETL audit log | `docs/evidence/etl_audit.txt` |
| Index consistency check | `docs/evidence/index_check.txt` |
| Secret scan | `docs/evidence/secret_scan.txt` |
| Git snapshot | `docs/evidence/git.txt` |
| Environment template | `.env.example` |
| Licence and attributions | `LICENSE`, `ATTRIBUTIONS.md` |
