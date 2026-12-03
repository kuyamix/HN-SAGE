# src/scripts/eval.py
"""
Retrieval ablation harness.

Runs each configuration in an isolated subprocess (so env vars and the FAISS
index load cleanly), then prints a single comparison table.

Usage:
    python -m src.scripts.eval
    python -m src.scripts.eval --verbose
"""
import os
import subprocess
import sys

EVAL_CODE = r'''
import os
import time
import logging
import warnings

logging.basicConfig(level=logging.ERROR)
warnings.filterwarnings("ignore")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

from src.core.retrieval import init_retrieval, hybrid_search

# ---------------------------------------------------------------------------
# Golden set.
# NOTE: curate these against YOUR index. Matching is substring, case-insensitive,
# against (title + url + matched_doc). Add/remove terms to fit your corpus.
# ---------------------------------------------------------------------------
GOLDEN = [
    {"query": "Rust memory safety",                "expected": ["rust"]},
    {"query": "Python performance optimization",   "expected": ["python"]},
    {"query": "Go concurrency goroutines",         "expected": ["golang", "goroutine"]},
    {"query": "C++ templates metaprogramming",     "expected": ["c++", "cpp"]},
    {"query": "JavaScript bundler tooling",        "expected": ["javascript", "js "]},

    {"query": "PostgreSQL index performance",      "expected": ["postgres"]},
    {"query": "SQLite vs MySQL tradeoffs",         "expected": ["sqlite", "mysql"]},
    {"query": "database query optimization",       "expected": ["database", "query"]},
    {"query": "distributed consensus raft",        "expected": ["raft", "consensus"]},
    {"query": "caching strategy latency",          "expected": ["cache", "caching"]},

    {"query": "LLM fine-tuning approach",          "expected": ["llm", "fine-tun", "fine tun"]},
    {"query": "OpenAI API pricing",                "expected": ["openai"]},
    {"query": "machine learning benchmarks",       "expected": ["machine learning", "benchmark"]},
    {"query": "transformer attention mechanism",   "expected": ["transformer", "attention"]},
    {"query": "vector database embeddings",        "expected": ["embedding", "vector"]},

    {"query": "Linux kernel bugs",                 "expected": ["linux", "kernel"]},
    {"query": "Docker container security",         "expected": ["docker"]},
    {"query": "Kubernetes scaling issues",         "expected": ["kubernetes", "k8s"]},
    {"query": "self-hosting email server",         "expected": ["self-host", "email server"]},
    {"query": "browser privacy tracking",          "expected": ["browser", "privacy", "track"]},

    {"query": "startup funding rounds",            "expected": ["startup", "funding"]},
    {"query": "remote work productivity",          "expected": ["remote work"]},
    {"query": "GPU shortage supply chain",         "expected": ["gpu"]},
    {"query": "Apple silicon performance",         "expected": ["apple", "silicon", "m1", "m2"]},
    {"query": "password hashing security",         "expected": ["password", "hash", "bcrypt"]},
]


def _matches(hit, terms):
    hay = " ".join([
        hit.get("title") or "",
        hit.get("url") or "",
        hit.get("matched_doc") or "",
    ]).lower()
    return any(t.lower() in hay for t in terms)


def main():
    verbose = os.getenv("EVAL_VERBOSE") == "1"
    mode = os.getenv("RETRIEVAL_MODE", "hybrid")
    lam = os.getenv("MMR_LAMBDA", "0.5")

    init_retrieval()

    hits_total = 0
    mrr_total = 0.0
    latencies = []

    for item in GOLDEN:
        t0 = time.perf_counter()
        try:
            hits = hybrid_search(item["query"], k=5)
        except Exception as e:
            if verbose:
                print(f"QUERY|{item['query']}|ERROR|{e}", flush=True)
            latencies.append(0.0)
            continue
        latencies.append((time.perf_counter() - t0) * 1000.0)

        rr = 0.0
        for rank, h in enumerate(hits, 1):
            if _matches(h, item["expected"]):
                rr = 1.0 / rank
                break

        if rr > 0:
            hits_total += 1
        mrr_total += rr

        if verbose:
            print(f"QUERY|{item['query']}|{rr:.2f}", flush=True)

    n = max(len(GOLDEN), 1)
    recall = hits_total / n
    mrr = mrr_total / n
    latency = sum(latencies) / max(len(latencies), 1)

    print(f"RESULT|{mode}|{lam}|{recall:.4f}|{mrr:.4f}|{latency:.1f}", flush=True)


if __name__ == "__main__":
    main()
'''

# (RETRIEVAL_MODE, MMR_LAMBDA or None)
CONFIGS = [
    ("vector",  None),
    ("bm25",    None),
    ("hybrid",  1.0),   # pure RRF, no diversity penalty
    ("hybrid",  0.7),
    ("hybrid",  0.5),   # shipped default
    ("hybrid",  0.3),   # heavy diversity
]


def run_config(mode, lam, verbose=False):
    env = os.environ.copy()
    env["RETRIEVAL_MODE"] = mode
    if lam is not None:
        env["MMR_LAMBDA"] = str(lam)
    if verbose:
        env["EVAL_VERBOSE"] = "1"

    proc = subprocess.run(
        [sys.executable, "-c", EVAL_CODE],
        env=env,
        capture_output=True,
        text=True,
    )

    result_line = None
    for line in proc.stdout.splitlines():
        line = line.strip()
        if line.startswith("RESULT|"):
            result_line = line
        elif verbose and line.startswith("QUERY|"):
            print("   " + line)

    if result_line is None:
        print(f"   [!] {mode} λ={lam} failed:")
        print("   " + (proc.stderr.strip().splitlines() or ["(no output)"])[-1])
        return None

    _, m, l, recall, mrr, lat = result_line.split("|")
    return {
        "mode": m,
        "lambda": l,
        "recall": float(recall),
        "mrr": float(mrr),
        "latency": float(lat),
    }


def main():
    verbose = "--verbose" in sys.argv
    rows = []

    for mode, lam in CONFIGS:
        label = f"{mode}" + (f" / λ={lam}" if lam is not None else "")
        print(f"Running: {label} ...", flush=True)

        row = run_config(mode, lam, verbose=verbose)
        if row:
            rows.append(row)

    print()
    print(f"{'Configuration':<22} {'Recall@5':>10} {'MRR':>8} {'Latency':>10}")
    print("-" * 54)

    base = rows[0]["recall"] if rows else 0.0

    for r in rows:
        label = r["mode"] + (f" λ={r['lambda']}" if r["mode"] == "hybrid" else "")
        delta = r["recall"] - base
        marker = ""
        if r["mode"] == "hybrid" and abs(delta) > 0:
            marker = "  +" if delta > 0 else "  "
        print(
            f"{label:<22} {r['recall']*100:>9.1f}% {r['mrr']:>8.3f} {r['latency']:>8.1f}ms{marker}"
        )

    print()
    print("Baseline (vector-only) = first row. Positive deltas beat vector-only.")


if __name__ == "__main__":
    main()
