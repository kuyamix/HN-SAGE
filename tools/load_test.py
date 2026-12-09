#!/usr/bin/env python
"""Load test for HN-Sage.

Runs configurable concurrency levels against a running instance and reports
latency, throughput and error rate, covering the project requirement for at
least three load conditions including a stress case beyond expected capacity.

    python tools/load_test.py --base-url http://127.0.0.1:8000 --levels 1,5,20 --duration 60

Only read-only endpoints are exercised (no LLM calls, no session needed), so the
run costs nothing against the AI quota.
"""
import argparse
import asyncio
import random
import sys
import time

import httpx
import numpy as np

# (name, path, weight). Weights approximate a browsing session: occasional page
# health checks, more feed loads, most traffic on search.
MIX = [
    ("health", "/health", 1),
    ("stories", "/stories?limit=100", 2),
    ("search", "/search?q=rust+memory+safety&k=10", 2),
]

WEIGHTED = [item for item in MIX for _ in range(item[2])]


async def worker(client: httpx.AsyncClient, base_url: str, stop_at: float, results: list) -> None:
    while time.perf_counter() < stop_at:
        name, path, _ = random.choice(WEIGHTED)
        start = time.perf_counter()
        ok = False
        try:
            response = await client.get(f"{base_url}{path}")
            ok = 200 <= response.status_code < 400
        except Exception:
            ok = False
        results.append((name, (time.perf_counter() - start) * 1000.0, ok))


async def run_level(base_url: str, clients: int, duration: int) -> list:
    results: list = []
    limits = httpx.Limits(max_connections=clients * 2, max_keepalive_connections=clients)
    async with httpx.AsyncClient(limits=limits, timeout=httpx.Timeout(30.0)) as client:
        stop_at = time.perf_counter() + duration
        await asyncio.gather(
            *[worker(client, base_url, stop_at, results) for _ in range(clients)]
        )
    return results


def summarise(results: list, duration: int) -> dict | None:
    total = len(results)
    if total == 0:
        return None
    errors = sum(1 for _, _, ok in results if not ok)
    latencies = np.array([ms for _, ms, _ in results], dtype="float64")
    p50, p95, p99 = np.percentile(latencies, [50, 95, 99])

    per_endpoint = {}
    for name, ms, ok in results:
        bucket = per_endpoint.setdefault(name, {"n": 0, "errors": 0, "lat": []})
        bucket["n"] += 1
        bucket["errors"] += 0 if ok else 1
        bucket["lat"].append(ms)

    return {
        "total": total,
        "rps": total / duration,
        "error_rate": 100.0 * errors / total,
        "p50": p50,
        "p95": p95,
        "p99": p99,
        "max": float(latencies.max()),
        "per_endpoint": per_endpoint,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="HN-Sage load test")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--levels", default="1,5,20", help="comma-separated concurrency")
    parser.add_argument("--duration", type=int, default=60, help="seconds per level")
    parser.add_argument("--out", default=None, help="write the markdown table here")
    args = parser.parse_args()

    rows = []
    for clients in [int(x) for x in args.levels.split(",") if x.strip()]:
        print(f"\nlevel: {clients} concurrent client(s), {args.duration}s", flush=True)
        try:
            results = asyncio.run(run_level(args.base_url, clients, args.duration))
        except httpx.ConnectError:
            print(f"cannot reach {args.base_url} — is the server running?", file=sys.stderr)
            return 1

        stats = summarise(results, args.duration)
        if stats is None:
            print("no requests completed", file=sys.stderr)
            return 1

        rows.append((clients, stats))
        print(
            f"  {stats['total']} requests | {stats['rps']:.1f} req/s | "
            f"p50 {stats['p50']:.0f} ms | p95 {stats['p95']:.0f} ms | "
            f"errors {stats['error_rate']:.1f}%"
        )
        for name, bucket in sorted(stats["per_endpoint"].items()):
            print(
                f"    {name:<8} n={bucket['n']:<5} "
                f"p95={np.percentile(bucket['lat'], 95):.0f} ms "
                f"errors={bucket['errors']}"
            )

    lines = [
        "| Concurrent clients | Requests | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Errors |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for clients, s in rows:
        lines.append(
            f"| {clients} | {s['total']} | {s['rps']:.1f} | {s['p50']:.0f} | "
            f"{s['p95']:.0f} | {s['p99']:.0f} | {s['error_rate']:.1f}% |"
        )

    table = "\n".join(lines)
    print("\n" + table)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(table + "\n")
        print(f"\nwritten to {args.out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
