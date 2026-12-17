#!/usr/bin/env python
"""Calibrate the pre-generation sufficiency gate.

Queries /search for the answer-quality evaluation question set and prints the
top vector similarity for each. Pick MIN_TOP_SIMILARITY between the highest
negative-control score and the lowest answerable score.

    python tools/calibrate_gate.py \
        --base-url https://hn-sage-production.up.railway.app --k 8
"""
import argparse

import httpx

try:
    from eval_answers import QUESTIONS
except ImportError:
    from tools.eval_answers import QUESTIONS


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--k", type=int, default=8)
    args = parser.parse_args()

    base = args.base_url.rstrip("/")
    rows = []

    with httpx.Client(timeout=60.0) as client:
        for item in QUESTIONS:
            resp = client.get(f"{base}/search", params={"q": item["q"], "k": args.k})
            resp.raise_for_status()
            hits = resp.json()
            sims = [
                h["vector_similarity"]
                for h in hits
                if h.get("vector_similarity") is not None
            ]
            top = max(sims) if sims else None
            rows.append((item["id"], item["type"], top, item["q"]))
            shown = "none" if top is None else f"{top:.3f}"
            print(f"{item['id']:>3}  {item['type']:<10}  top_vec={shown:<6}  {item['q'][:64]}")

    negatives = [r[2] for r in rows if r[1] == "negative" and r[2] is not None]
    answerable = [r[2] for r in rows if r[1] == "answerable" and r[2] is not None]
    if negatives and answerable:
        print()
        print(f"highest negative top_vec : {max(negatives):.3f}")
        print(f"lowest answerable top_vec: {min(answerable):.3f}")
        print("Choose MIN_TOP_SIMILARITY between these two values (just above the negative).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
