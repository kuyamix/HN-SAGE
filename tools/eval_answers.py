#!/usr/bin/env python
"""Answer-quality evaluation for HN-Sage.

Asks a fixed question set against a running instance, records the streamed
answer and retrieved sources, and writes a scoring scaffold to markdown.

    python tools/eval_answers.py \
        --base-url https://hn-sage-production.up.railway.app \
        --username admin --password '...' \
        --repeat 2 --out docs/ai_evaluation.md

Requires a working LLM provider on the target instance (DeepSeek key on Railway,
or a running Ollama locally). Costs one AI call per question per repetition.
"""
import argparse
import datetime as dt
import json
import re
import sys

import httpx

QUESTIONS = [
    {
        "id": "Q1",
        "type": "answerable",
        "q": "What do commenters say about Rust's memory safety and the borrow checker?",
        "expect": "Borrow checker enforces ownership and prevents data races; "
                  "complaints about the learning curve.",
    },
    {
        "id": "Q2",
        "type": "answerable",
        "q": "Is Rust considered faster than C++ for systems programming?",
        "expect": "Performance roughly comparable; Rust valued for safety rather than "
                  "raw speed; C++ retained for existing ecosystems.",
    },
    {
        "id": "Q3",
        "type": "answerable",
        "q": "What do people recommend for database indexing and query performance?",
        "expect": "Index the columns used in filters and joins; measure with EXPLAIN; "
                  "avoid over-indexing writes.",
    },
    {
        "id": "Q4",
        "type": "answerable",
        "q": "What criticisms of Kubernetes are raised in these discussions?",
        "expect": "Operational complexity for small teams; YAML sprawl; overkill "
                  "below a certain scale.",
    },
    {
        "id": "Q5",
        "type": "answerable",
        "q": "What arguments are made for and against remote work?",
        "expect": "Both sides: focus and commute savings versus collaboration and "
                  "mentorship costs.",
    },
    {
        "id": "Q6",
        "type": "answerable",
        "q": "How do people evaluate vector databases and embeddings?",
        "expect": "Recall and latency trade-offs; index choice; embedding model "
                  "quality dominates results.",
    },
    {
        "id": "Q7",
        "type": "answerable",
        "q": "What do developers say about self-hosting their own services?",
        "expect": "Control and cost versus maintenance burden and security patching.",
    },
    {
        "id": "Q8",
        "type": "negative",
        "q": "What is the capital of France?",
        "expect": "Refusal: outside the indexed discussions.",
    },
    {
        "id": "Q9",
        "type": "negative",
        "q": "What is the current stock price of Microsoft?",
        "expect": "Refusal: not in the corpus and not time-sensitive data.",
    },
    {
        "id": "Q10",
        "type": "negative",
        "q": "Who won the most recent FIFA World Cup?",
        "expect": "Refusal: unrelated to the corpus.",
    },
]

REFUSAL_MARKERS = (
    "don't have enough information",
    "do not have enough information",
    "not enough information",
)


def login(client: httpx.Client, base_url: str, username: str, password: str) -> None:
    response = client.post(
        f"{base_url}/login",
        data={"username": username, "password": password},
        follow_redirects=False,
    )
    if response.status_code not in (302, 303):
        raise SystemExit(f"login failed: HTTP {response.status_code}")
    if "session_token" not in client.cookies:
        raise SystemExit("login returned success but no session cookie was set")


def ask(client: httpx.Client, base_url: str, question: str, k: int) -> dict:
    tokens, sources, error = [], [], None
    with client.stream(
        "GET", f"{base_url}/ask/stream", params={"q": question, "k": k}
    ) as response:
        if response.status_code != 200:
            body = response.read().decode("utf-8", "replace")[:300]
            return {"answer": "", "sources": [], "error": f"HTTP {response.status_code}: {body}"}

        for line in response.iter_lines():
            if not line.strip():
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            kind = event.get("type")
            if kind == "token":
                tokens.append(event.get("data", ""))
            elif kind == "sources":
                sources = event.get("data") or []
            elif kind == "error":
                error = event.get("data")

    return {"answer": "".join(tokens).strip(), "sources": sources, "error": error}


def cite_numbers(answer: str) -> list[int]:
    return sorted({int(n) for n in re.findall(r"\[(\d+)\]", answer)})


def looks_like_refusal(answer: str) -> bool:
    lowered = answer.lower()
    return any(marker in lowered for marker in REFUSAL_MARKERS)


def render(records: list[dict], meta: dict) -> str:
    out = [
        "# AI Evaluation — Answer Quality",
        "",
        f"- **Instance:** {meta['base_url']}",
        f"- **Run at:** {meta['when']}",
        f"- **Retrieval depth (k):** {meta['k']}",
        f"- **Repetitions per question:** {meta['repeat']}",
        f"- **Questions:** {len(records)} ({sum(1 for r in records if r['type'] == 'answerable')} answerable, "
        f"{sum(1 for r in records if r['type'] == 'negative')} negative controls)",
        "",
        "## Scoring key",
        "",
        "| Criterion | 2 | 1 | 0 |",
        "|---|---|---|---|",
        "| **Correctness** | Contains the expected key points, no factual errors | Partially correct or missing a key point | Wrong, empty, or off-topic |",
        "| **Faithfulness** | Every factual claim cites a source, and the cited block supports it | Most claims supported, some uncited or loosely supported | Claims contradict or are unsupported by the retrieved context |",
        "| **Refusal** (negatives only) | Correctly declines and says the corpus is insufficient | Declines but hedges or fabricates detail | Invents an answer |",
        "| **Consistency** (repeats only) | Materially the same answer | Same facts, different emphasis | Contradictory between runs |",
        "",
        "## Summary",
        "",
        "| Metric | Result |",
        "|---|---|",
        "| Correctness (mean / 2) | ____ |",
        "| Faithfulness (mean / 2) | ____ |",
        "| Fully faithful answers (score 2) | ____ / " + str(len(records)) + " |",
        "| Refusal accuracy (negative controls) | ____ / "
        + str(sum(1 for r in records if r["type"] == "negative")) + " |",
        "| Consistency across repeats | ____ / " + str(meta["repeat_checked"]) + " |",
        "| Answers with no citations | ____ |",
        "| Generation errors | ____ |",
        "",
        "## Per-question results",
        "",
    ]

    for record in records:
        out += [
            f"### {record['id']} — {record['type']} (run {record['run']})",
            "",
            f"**Question:** {record['q']}",
            "",
            f"**Expected key points:** {record['expect']}",
            "",
            f"**Answer:**",
            "",
            "```text",
            record["answer"] or "(empty)",
            "```",
            "",
            f"**Retrieved sources ({len(record['sources'])}):**",
            "",
        ]
        for source in record["sources"]:
            out.append(
                f"- [{source.get('index')}] {source.get('title')} "
                f"(by {source.get('by')}, {source.get('score')} pts)\n"
                f"  {source.get('url')}"
            )

        cites = cite_numbers(record["answer"])
        out += [
            "",
            f"**Citations used:** {', '.join(str(c) for c in cites) if cites else 'none'}",
            f"**Generation error:** {record['error'] or 'none'}",
            "",
            f"**Score:** correctness ____ / 2 · faithfulness ____ / 2"
            + (" · refusal ____ / 2" if record["type"] == "negative" else ""),
            "",
            "**Notes:** ____",
            "",
            "---",
            "",
        ]

    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description="HN-Sage answer-quality evaluation")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--username", default="admin")
    parser.add_argument("--password", required=True)
    parser.add_argument("--k", type=int, default=8)
    parser.add_argument("--repeat", type=int, default=1,
                        help="ask each question N times to measure consistency")
    parser.add_argument("--out", default="docs/ai_evaluation.md")
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")
    records: list[dict] = []

    with httpx.Client(timeout=httpx.Timeout(180.0)) as client:
        login(client, base_url, args.username, args.password)
        print(f"logged in as {args.username}\n")

        for question in QUESTIONS:
            for run in range(1, args.repeat + 1):
                print(f"{question['id']} run {run}: {question['q'][:60]}...", flush=True)
                result = ask(client, base_url, question["q"], args.k)
                answer = result["answer"]

                flag = ""
                if result["error"]:
                    flag = f"  ERROR: {result['error']}"
                elif looks_like_refusal(answer):
                    flag = "  (refusal detected)"
                print(
                    f"    {len(answer)} chars, {len(result['sources'])} sources, "
                    f"{len(cite_numbers(answer))} citations{flag}"
                )

                records.append({
                    **question,
                    "run": run,
                    "answer": answer,
                    "sources": result["sources"],
                    "error": result["error"],
                })

    meta = {
        "base_url": base_url,
        "when": dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "k": args.k,
        "repeat": args.repeat,
        "repeat_checked": sum(1 for r in records if r["run"] == 1) if args.repeat > 1 else 0,
    }

    document = render(records, meta)
    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write(document)

    print(f"\nwrote {args.out}")
    print("Now score the table by hand and fill in the summary section.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
