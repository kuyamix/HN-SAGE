# Load Test Results

- **Tool:** `tools/load_test.py`
- **Command:** `python tools/load_test.py --levels 1,5,20 --duration 60`
- **Target:** <attach the URL you tested against>
- **Duration:** 60 s per concurrency level
- **Workload mix:** `health` 1, `stories?limit=100` 2, `search?q=rust+memory+safety&k=10` 2 (weighted; read-only, no LLM calls)
- **Environment:** <client machine CPU/RAM/OS, Python version; server: Railway single replica>
- **Limitation:** five-client p95 (257 ms) exceeds the 250 ms NFR target; this is documented as missed in `docs/report.md` §1.2.



| Concurrent clients | Requests | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Errors |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1223 | 20.4 | 49 | 79 | 144 | 0.0% |
| 5 | 2223 | 37.0 | 127 | 257 | 369 | 0.0% |
| 20 | 2124 | 35.4 | 579 | 1063 | 1345 | 0.0% |
