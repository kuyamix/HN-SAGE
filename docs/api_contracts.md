# HN-Sage API Contracts

**Base URL (live):** https://hn-sage-production.up.railway.app  
**Local:** http://localhost:8000  
**OpenAPI / Swagger UI:** `GET /docs` · schema at `GET /openapi.json`

This document is the hand-written contract for the routes in
`src/api/routes.py`, `src/api/auth.py` and `src/api/admin.py`. Where the two
disagree, the code is authoritative.

## 1. Conventions

### Content types

| Path group | Success response |
|---|---|
| `/health`, `/stories`, `/search`, `/analytics`, `/api/*` | `application/json` |
| `/ask/stream`, `/summarize` | `application/x-ndjson` (stream) |
| `/login`, `/register`, `/request-invite`, `/admin` | `text/html` |
| `POST /login`, `POST /register`, `POST /request-invite`, `GET /logout` | `303 See Other` redirect |

### Authentication

- Session cookie name: `session_token` — a signed, timed token
  (`URLSafeTimedSerializer`, 24-hour lifetime, `HttpOnly`, `SameSite=Lax`;
  `Secure` is derived from the request scheme or `COOKIE_SECURE`).
- Issued by `POST /login` and `POST /register`; cleared by `GET /logout`.
- Roles: `member` and `admin`. Admin-only routes use `require_admin`.
- Some JSON read endpoints (`/health`, `/stories`, `/search`, `/analytics`) do
  not check a session in the route handler; the SPA entry point `/` does.

### Error format

FastAPI `HTTPException` responses are JSON:

```json
{ "detail": "Not authenticated" }
```

Request validation errors return HTTP 422 with FastAPI's standard `detail`
array. Redirects use 307 (dependency-based auth) or 303 (form routes).

### Rate limits (in-memory, per IP)

| Bucket | Limit |
|---|---|
| Login / register | 5 per 60 s (`LOGIN_RATE_LIMIT` / `LOGIN_RATE_WINDOW`) |
| Invitation request | 3 per 300 s |

Exceeded: HTTP 429 `{ "detail": "Too many attempts. Please wait and try again." }`

### AI quotas (rolling 24 h)

`QUOTA_ASK_PER_DAY=50`, `QUOTA_SUMMARIZE_PER_DAY=30`; administrators are
exempt. Exceeded: HTTP 429
`{ "detail": "Daily limit reached for ask (used/limit in the last 24 hours). Try again later or contact an administrator." }`

### Streaming events (NDJSON)

Each line is one JSON object:

```json
{"type": "sources", "data": [{"index": 1, "title": "...", "by": "...", "score": 120, "url": "https://..."}]}
{"type": "token", "data": "partial answer text"}
{"type": "error", "data": "message"}
{"type": "done"}
```

## 2. Endpoint index

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/` | session (307 to `/login`) | Main application shell |
| GET | `/health` | none | Service status and corpus counts |
| GET | `/stories?limit=` | none | Recent stories (both sources) |
| GET | `/search?q=&k=` | none | Hybrid retrieval |
| GET | `/ask/stream?q=&k=` | session | RAG answer stream (uses ask quota) |
| GET | `/summarize?url=` | session | URL summarisation stream (uses summarize quota) |
| GET | `/analytics?limit=&source=` | none | Warehouse aggregates |
| GET | `/api/quota` | session | Current account usage vs limits |
| GET | `/api/me` | session | Current username and role |
| GET | `/login` | none | Login page |
| POST | `/login` | none | Authenticate (form) |
| GET | `/logout` | none | Clear session and redirect |
| GET | `/request-invite` | none | Access-request page |
| POST | `/request-invite` | none | Submit an email for access |
| GET | `/register?invite=` | none | Registration page |
| POST | `/register` | none | Create account via invite or key |
| GET | `/admin` | admin page | Admin UI (redirects if not admin) |
| GET | `/api/admin/overview` | admin | Counts summary |
| GET | `/api/admin/users` | admin | List accounts |
| PATCH | `/api/admin/users/{username}?role=` | admin | Change role |
| DELETE | `/api/admin/users/{username}` | admin | Delete account |
| GET | `/api/admin/requests` | admin | List access requests |
| POST | `/api/admin/requests/{req_id}/approve` | admin | Approve request, mint invite |
| POST | `/api/admin/requests/{req_id}/reject` | admin | Reject request |
| GET | `/api/admin/invites` | admin | List invites |
| POST | `/api/admin/invites?count=` | admin | Mint invites |
| DELETE | `/api/admin/invites/{token}` | admin | Revoke unused invite |
| GET | `/api/admin/usage?days=` | admin | AI usage per user/day |
| POST | `/api/admin/ingest` | admin | Start background ingestion |
| POST | `/api/admin/etl` | admin | Start background warehouse ETL |

Admin JSON endpoints: unauthenticated → **307** `Location: /login`; signed in
as a member → **403** `{ "detail": "Administrator access required" }`.

---

## 3. Application endpoints

### GET /health

**Response 200**

```json
{
  "ok": true,
  "mode": "hybrid",
  "vectors": 11011,
  "story_rows": 1299,
  "chunk_rows": 8775,
  "llm_model": "openai/deepseek-chat",
  "source_counts": {"hn": 1151, "lobsters": 148},
  "limits": {"ask": 50, "summarize": 30}
}
```

`vectors` is `0` when the FAISS index is not loaded (the container stays healthy
so it can recover).

### GET /stories?limit=100

Query: `limit` integer 1–200 (default 100). Returns up to half from each source
then merges by `time` descending.

**Response 200**

```json
[
  {
    "id": "hn:12345",
    "source": "hn",
    "title": "Example story",
    "url": "https://example.com/post",
    "by": "alice",
    "score": 120,
    "descendants": 30,
    "time": 1700000000,
    "text": "",
    "comments": [
      {"id": "999", "parent_id": null, "by": "bob", "text": "comment text", "depth": 0}
    ]
  }
]
```

### GET /search?q=&k=

Query: `q` required, min length 1; `k` integer 1–30 (default 10).

**Response 200**

```json
[
  {
    "id": "hn:1",
    "title": "Rust memory safety",
    "url": "https://example.com/rust",
    "by": "alice",
    "score": 120,
    "descendants": 30,
    "time": 1700000000,
    "text": "",
    "comments": [],
    "similarity": 1.0,
    "matched_chunk_idx": 0,
    "matched_doc": "Title: Rust memory safety\n\n...",
    "source": "hn",
    "vector_similarity": 0.686
  }
]
```

- `similarity` is the normalized RRF relevance in [0, 1] (top hit = 1.0).
- `vector_similarity` is the cosine between query and matched chunk (> may be
  `null` if no vector is resolved). It is the input to the sufficiency gate.

### GET /ask/stream?q=&k=

Session required; quota endpoint `ask`; `q` required; `k` 1–30 (default 8).

**Errors**

| Status | Body |
|---|---|
| 401 | `{ "detail": "Not authenticated" }` |
| 422 | validation array |
| 429 | quota message |

**Response 200** — `application/x-ndjson` stream:

```json
{"type":"sources","data":[{"index":1,"title":"...","by":"...","score":120,"url":"https://..."}]}
{"type":"token","data":"Grounded answer text [1] ..."}
{"type":"done"}
```

**Pre-generation sufficiency gate:** when no hits are retrieved, or the best
`vector_similarity` is below `MIN_TOP_SIMILARITY` (deployment value **0.40**),
the server does **not** call the LLM and emits:

```json
{"type":"sources","data":[]}
{"type":"token","data":"I don't have enough information in the current stories to answer that."}
{"type":"done"}
```

Generation errors are emitted as `{"type":"error","data":"..."}` followed by
`done`. Quota usage is recorded before generation.

### GET /summarize?url=

Session required; quota endpoint `summarize`; `url` required.
Only `http` and `https` are accepted; hosts resolving to private/loopback/
link-local address space are rejected (SSRF guard).

**Errors** (JSON, before streaming)

| Status | Example detail |
|---|---|
| 400 | `Only http and https URLs can be summarized.` |
| 400 | `That host resolves to a private address.` |
| 400 | `Could not resolve that host.` |
| 400 | `The site refused the request (HTTP 403)...` |
| 400 | `Failed to parse PDF: ...` |
| 400 | `The page loaded but contained no readable text...` |
| 400 | `Failed to fetch URL: ...` |
| 401 | `Not authenticated` |
| 429 | quota message |

**Response 200** — `application/x-ndjson` with `sources` (empty), `token`,
`error`, `done` events.

### GET /analytics?limit=&source=

Query: `limit` 1–100 (default 15); `source` optional (`hn` or `lobsters`).
The source filter applies to all blocks.

**Response 200**

```json
{
  "sources": [
    {
      "source_name": "hn",
      "count": 1151,
      "share_pct": 88.6,
      "mean_score": 192.3,
      "median_score": 78.0,
      "mean_comments": 101.7,
      "median_comments": 27.0
    }
  ],
  "engagement": {
    "total_stories": 1299,
    "total_comments": 102053,
    "median_comments": 20.0,
    "zero_comment_pct": 11.7,
    "top_decile_comment_pct": 56.9
  },
  "top_authors": [
    {
      "username": "DeepLogin",
      "stories": 12,
      "median_score": 451.1,
      "mean_score": 451.1,
      "total_score": 5413
    }
  ],
  "recent_facts": [
    {
      "story_id": "hn:12345",
      "title": "Example story",
      "score": 120,
      "num_comments": 30,
      "username": "alice",
      "source_name": "hn",
      "year": 2026,
      "month": 12,
      "day": 9
    }
  ]
}
```

`top_authors` is ranked by median score per story and includes only authors
with at least two stories.

### GET /api/quota

Session required. **Response 200**

```json
{
  "role": "member",
  "exempt": false,
  "ask": {"used": 0, "limit": 50},
  "summarize": {"used": 0, "limit": 30},
  "recent_hourly_activity": 0
}
```

### GET /api/me

Session required. **Response 200** — `{"username": "admin", "role": "admin"}`.
Unauthenticated: `401 {"detail":"Not authenticated"}`.

---

## 4. Authentication and access routes

### GET /login · POST /login

`POST /login` (form: `username`, `password`).
Success: **303** `Location: /` + `Set-Cookie: session_token=...`.
Invalid credentials: **200 HTML** with the login form and an error message.
Rate limited: **429**.

### GET /logout

**303** `Location: /login`; deletes the session cookie.

### GET /request-invite · POST /request-invite

`POST` form field `email`. Success: **200 HTML** confirmation. Validation
error: **200 HTML** with message. Rate limited: **429**.

### GET /register · POST /register

`GET /register?invite=<token>` renders the registration form; without an invite
when `REGISTRATION_KEY` is unset, it redirects **303** to `/login`.

`POST /register` form fields: `username`, `password`, `email`,
`registration_key`, `invite_token`.
Success: **303** `Location: /` + session cookie.
Errors (validation/used invite/email mismatch) render the form with **200 HTML**;
missing invite when public registration is disabled: **403
{"detail":"Registration is disabled."}**; rate limited: **429**.

---

## 5. Administration routes

### GET /admin

HTML administration page. Not signed in → **303** `/login`; not an admin → **303** `/`.

### GET /api/admin/overview

```json
{
  "stories": 1299,
  "chunks": 8775,
  "users": 3,
  "invites_unused": 2,
  "invites_used": 1,
  "requests_pending": 0,
  "ai_calls_24h": 12,
  "per_source": {"hn": 1151, "lobsters": 148}
}
```

### GET /api/admin/users · PATCH · DELETE

`GET` → `[{"username":"admin","role":"admin","created_at":1700000000}]`

`PATCH /api/admin/users/{username}?role=member|admin`
→ `{"ok": true}`; **400** invalid role or `Cannot remove the last administrator`;
**404** `User not found`.

`DELETE /api/admin/users/{username}`
→ `{"ok": true}`; **400** `You cannot delete your own account` /
`Cannot delete the last administrator`; **404**.

### Access requests

`GET /api/admin/requests`

```json
[{"id": 1, "email": "a@example.com", "status": "pending",
  "created_at": 1700000000, "decided_at": null,
  "decided_by": null, "invite_token": null}]
```

`POST /api/admin/requests/{req_id}/approve`

```json
{"ok": true, "url": "https://.../register?invite=...", "email_sent": false,
 "email": "a@example.com"}
```

**404** request not found; **400** `Request already decided`.

`POST /api/admin/requests/{req_id}/reject` → `{"ok": true}`; **404** / **400**
as above.

### Invites

`GET /api/admin/invites` → list of
`{"token","email","url","created_by","created_at","used_at","used_by"}`.

`POST /api/admin/invites?count=1` (count clamped 1–20)
→ `{"ok": true, "invites": [{"token": "...", "url": "https://.../register?invite=..."}]}`.

`DELETE /api/admin/invites/{token}` → `{"ok": true}`; **404**
`Invite not found or already used`.

### Usage

`GET /api/admin/usage?days=7` (days clamped 1–90)

```json
{
  "window_days": 7,
  "total": 12,
  "per_user": [{"username":"admin","ask_calls":5,"summarize_calls":1,"total":6}],
  "per_day": [{"day":"2026-12-17","count":4}]
}
```

### Maintenance

`POST /api/admin/ingest` → **200**
`{"ok": true, "message": "Ingestion started in the background (...). This takes several minutes."}`
(runs in a background task; uses `INGEST_LIMIT` HN stories and
`max(INGEST_LIMIT // 7, 5)` Lobsters stories).

`POST /api/admin/etl` → **200** `{"ok": true, "message": "ETL started in the background."}`.

---

## 6. Representative error catalogue

| Status | Where | Body |
|---|---|---|
| 307 | protected HTML / admin dependency | redirect to `/login` |
| 401 | `/api/me`, `/api/quota`, `/ask/stream`, `/summarize` | `{"detail":"Not authenticated"}` |
| 403 | admin dependency (member) | `{"detail":"Administrator access required"}` |
| 403 | `POST /register` without invite when registration disabled | `{"detail":"Registration is disabled."}` |
| 404 | admin user/request/invite operations | `{"detail":"... not found"}` |
| 400 | admin validation (role, last admin, own account) | `{"detail":"..."}` |
| 400 | `/summarize` URL/SSRF/parse failures | `{"detail":"..."}` |
| 422 | FastAPI query/form validation | standard validation array |
| 429 | login/register/request rate limits | `{"detail":"Too many attempts. Please wait and try again."}` |
| 429 | AI quota exceeded | `{"detail":"Daily limit reached for ..."}` |
