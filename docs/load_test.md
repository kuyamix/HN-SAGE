# HN-Sage Load and Stress Test Results

## Test setup

| Item | Value |
|---|---|
| Tool | `tools/load_test.py` |
| Command | `python tools/load_test.py --base-url http://127.0.0.1:8000 --levels 1,5,20 --duration 60` |
| Target | Local `uvicorn` instance (`http://127.0.0.1:8000`), client and server on the same laptop |
| Client hardware | Lenovo Y50 — Intel Core i7-4710HQ @ 2.50 GHz, 16 GB RAM, 64-bit Windows |
| Duration | 60 seconds per concurrency level |
| Workload mix | `GET /health` (weight 1) · `GET /stories?limit=100` (weight 2) · `GET /search?q=rust+memory+safety&k=10` (weight 2) — read-only, no LLM calls, no session needed |
| Concurrency levels | 1, 5, and 20 concurrent clients |

## Results

| Concurrent clients | Requests | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Errors |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1223 | 20.4 | 49 | 79 | 144 | 0.0% |
| 5 | 2223 | 37.0 | 127 | 257 | 369 | 0.0% |
| 20 | 2124 | 35.4 | 579 | 1063 | 1345 | 0.0% |

## Interpretation

- At 1 client throughput is 20.4 req/s with p95 79 ms.
- At 5 clients (the expected operating load) throughput rises to 37.0 req/s; p95 is **257 ms**, which exceeds the 250 ms NFR target and is therefore documented as **not met** in `docs/report.md` §1.2 (per-endpoint `/search` p95 is 314 ms).
- At 20 clients (stress condition) throughput falls slightly to 35.4 req/s while p95 rises to 1,063 ms and p50 to 579 ms. The system remains error-free (0.0%) but saturates.
- Throughput peaks at 5 clients and latency increases sharply at 20 clients, indicating resource contention on the single-process server.

## Limitations

- Client and server share the same laptop, so CPU and memory costs are not isolated.
- The workload is read-only (health, feed, search) and does not exercise LLM generation, session authentication, or ingestion writes.
- Results are a dated snapshot; the deployed Railway instance may have different resources.
