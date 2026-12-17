# HN-Sage — 10-Step Demo Script

**Duration:** ~5 minutes
**Live:** https://hn-sage-production.up.railway.app
**Repository:** https://github.com/kuyamix/HN-SAGE

## Pre-demo checklist (2–3 minutes before)

- [ ] **Warm the service** — open `/health` in a browser; expect HTTP 200 JSON. Cold
      start takes ~15–25 s; warming avoids a stall in front of the panel.
- [ ] Have the **admin credentials** ready (from `.env` / Railway variables — never
      committed to the repo).
- [ ] Have a **terminal open at the repo root** with the virtual environment active;
      confirm `python -m pytest tests -v` runs.
- [ ] Use **two browser profiles**: Window A signed in as administrator, Window B
      incognito as a visitor.
- [ ] Corpus counts are a **dated snapshot** (1,399 stories / 9,580 passages /
      9,580 vectors after the index prune). Quote live values from `/health`.

---

## Step 1 — Sign in as administrator (~15 s)

**Action:** Open the live URL; it redirects to `/login`. Sign in with the admin account.

**Show:** The HN-Sage feed and the **Admin** link appearing in the header.

**Say:** "HN-Sage is invite-only. Sign-in issues a signed, HTTP-only session cookie."

**Fallback:** If the page times out, wait 15–25 s for a cold start and refresh;
confirm `/health` responds.

---

## Step 2 — Request an invite as a visitor (~20 s)

**Action (Window B):** Go to `/request-invite`, enter an email address, submit.

**Show:** The "Request received" confirmation page.

**Say:** "Public registration is disabled. Visitors request access; requests are
rate-limited and the response never reveals whether an email was already submitted."

**Fallback:** Use a valid email format. If rate-limited (3 requests per 5 minutes per
IP), wait or use a different network/profile.

---

## Step 3 — Approve the request and register (~35 s)

**Action (Window A):** Open `/admin` → **Access requests** → **Approve** the pending
request. Copy the generated invite link (shown in the UI; SMTP is not configured in the
demo deployment).

**Action (Window B):** Open the invite link → register a username/password (and the
invited email if prompted) → you are signed in as a member.

**Show:** Approved request, single-use invite token, member session on the feed.

**Say:** "Approval mints a single-use token bound to the requester's email. The member
account gets the standard daily AI quotas."

**Fallback:** If the email is not sent (SMTP off), copy the link from the admin panel.
If the invite was already used, mint a fresh invite from the admin panel.

---

## Step 4 — Source filter (~15 s)

**Action (Window B):** Click **All Sources**, **Hacker News**, **Lobsters**.

**Show:** The feed and counts changing per source.

**Say:** "Two heterogeneous sources are integrated through adapters. The live corpus
holds 1,399 stories; the exact per-source counts are shown here and in `/health`."

**Fallback:** Press `s` to cycle source filters.

---

## Step 5 — Semantic search (~20 s)

**Action (Window B):** Click **Semantic**, type `rust memory safety`, press Enter.

**Show:** Ranked result cards with the matched passage and a normalized similarity
score; open one result to show the source link.

**Say:** "Search is hybrid: FAISS dense vectors plus SQLite FTS5 BM25, fused with
Reciprocal Rank Fusion and re-ranked with MMR for diversity (λ = 0.7). On a 25-query
benchmark, hybrid scored 92% Recall@5 versus 88% for vectors alone and 28% for BM25."

**Fallback:** Try another query (`SQLite vs MySQL`, `self-hosting email server`). If
`/health` reports `vectors: 0`, the index is missing — a known deployment limitation.

---

## Step 6 — Ask AI with citations (~45 s)

**Action (Window B):** Click **Ask AI**, ask:
*"What do developers say about self-hosting their own services?"*
Watch the streamed answer.

**Show:** The streaming answer with `[n]` citation markers and the numbered source
list with links.

**Say:** "The top passages are retrieved, inserted into the prompt as numbered
context, and DeepSeek streams the answer as NDJSON. The prompt requires answers to use
only the context and cite sources. We evaluated this: the initial run scored 0.79/2
correctness and 0.36/2 faithfulness, with refusal accuracy 2/6. We then added a
pre-generation sufficiency gate — it refuses out-of-domain questions before calling
the LLM when the best vector similarity is below 0.40. The re-run scored 0.93/2
faithfulness, 6/6 refusal accuracy and 9/10 consistency, though correctness fell to
0.57/2 because some answerable questions (Q3, Q5) were refused."

**Fallback:** If the stream stalls or errors, wait and retry once. If the provider is
unavailable, switch to **Keyword** mode and mention the provider abstraction
(Ollama locally, DeepSeek in the cloud). Ask a clearly out-of-corpus question to show
the gate: it returns the standard refusal with zero sources and no LLM call.

---

## Step 7 — AI usage charts (~20 s)

**Action (Window A):** Open `/admin` → **Usage** section (last 7 days).

**Show:** Per-user and per-day usage counts/charts.

**Say:** "Every Ask AI and summarize call is recorded in `usage_events`. That backs
the per-account quotas (50 asks and 30 summarizations per rolling 24 hours; admins are
recorded but exempt) and the usage dashboard."

**Fallback:** Refresh the page if the just-recorded member call is not yet visible.

---

## Step 8 — Analytics tab (~20 s)

**Action (Window A):** Return to the main page → click **Analytics**.

**Show:** Source mix, engagement metrics, top authors and recent facts from the
warehouse.

**Say:** "Analyses run over a star schema — `dw_fact_stories` with source, author and
time dimensions — populated by the ETL job. The latest ETL run (id 2) read 1,399
stories, wrote 1,399 facts, rejected 0 rows and took 28 ms; the earlier run (id 1)
read 1,299 in 40 ms. Every run is audited in `dw_etl_runs`. The dashboard shows
medians alongside means and ranks authors by median score per story, because
engagement is heavily right-skewed."

**Fallback:** If charts fail to load (CDN blocked), show the facts table and
`docs/analytics.md`.

---

## Step 9 — Run the automated test suite (~30 s)

**Action (terminal at repo root):**

```text
python -m pytest tests -v
```

**Show:** **21 passed** — 14 unit tests and 7 integration tests.

**Say:** "The suite covers the schema and migrations, BM25 matching, RRF ranking, MMR
selection, chunking, HTML cleaning, bcrypt hashing, single-use invites, quota
enforcement, ETL validation, health, auth redirects, login, search, stories, the
ask-stream auth check, the ETL warehouse audit, and three sufficiency-gate tests."

**Fallback:** The first run may take a few seconds while the embedding model loads
(tests use `HF_HUB_OFFLINE=1`). If dependencies are missing, run
`pip install -r requirements.txt`. Tests create their own temporary database under
`tests/.tmp`.

---

## Step 10 — Verify state on `/health` (~20 s)

**Action:** Open `https://hn-sage-production.up.railway.app/health` (or `curl` it).

**Show:** JSON response (live example; `source_counts` omitted for brevity — see
`docs/evidence/health.json`):

```json
{"ok": true, "mode": "hybrid", "vectors": 9580, "story_rows": 1399,
 "chunk_rows": 9580, "llm_model": "openai/deepseek-chat",
 "limits": {"ask": 50, "summarize": 30},
 "min_top_similarity": 0.4}
```

**Say:** "This is a single-replica deployment backed by a persistent Railway volume at
`/data`. Counts survive redeploys — the database path is validated at startup rather
than silently created. The index was pruned back to one vector per chunk (9,580 =
9,580). The counts are a dated snapshot; the corpus changes only when an administrator
triggers ingestion, because the background loop is disabled (`AUTO_INGEST=0`). The
sufficiency-gate threshold is exposed here as `min_top_similarity`."

**Fallback:** If the JSON shows `vectors: 0`, the index is missing — rebuild with
`python -m src.scripts.rebuild_index`. If a count differs from this script, quote the
live `/health` value and explain that ingestion is manual and the report records a
dated snapshot.

---

## Timing summary

| # | Step | Time |
|---|---|---|
| 1 | Admin sign-in | 15 s |
| 2 | Visitor requests invite | 20 s |
| 3 | Admin approves; visitor registers | 35 s |
| 4 | Source filter | 15 s |
| 5 | Semantic search | 20 s |
| 6 | Ask AI with citations | 45 s |
| 7 | AI usage charts | 20 s |
| 8 | Analytics tab | 20 s |
| 9 | `pytest tests -v` | 30 s |
| 10 | `/health` persistence check | 20 s |
| **Total** | | **~4 min 40 s** |
