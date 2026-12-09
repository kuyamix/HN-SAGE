#!/usr/bin/env python
"""Fill the scoring blanks in docs/ai_evaluation.md.

    python tools/apply_ai_scores.py --path docs/ai_evaluation.md
"""
import argparse
import re
from pathlib import Path

# (question, run) -> (correctness, faithfulness, refusal, note)
# None means not applicable (negative controls have no correctness score).
SCORES = {
    ("Q1", 1): (1, 0, None, "No citations emitted; claims are attributed to named commenters without [n] markers, so grounding cannot be verified. Covers the memory-safety point but omits the learning-curve criticism and mislabels submission authors as commenters."),
    ("Q1", 2): (1, 0, None, "Same content, still uncited. Adds a tangential aside about formal verification (source 4) that does not answer the question."),
    ("Q2", 1): (1, 0, None, "Overstates the case ('generally faster than C++'); invents 'a study by the Rust compiler team'; cites an ESLint discussion and a Roc release for benchmark claims they do not contain."),
    ("Q2", 2): (1, 0, None, "Better hedged, but no citations at all; the benchmark-shootout claims are unsourced."),
    ("Q3", 1): (1, 0, None, "Correctly notes there is no direct recommendation, then infers from sources that do not discuss indexing; citations 1-3 do not support the bullets."),
    ("Q3", 2): (0, 0, None, "Asserts recommendations (schema design, BM25, MFT directory walking) absent from the sources; the MFT point is unrelated to database indexing."),
    ("Q4", 1): (0, 0, None, "None of the listed criticisms concern Kubernetes: 'drone attacks' cites The short age of dragon riders, 'KL divergence' cites an arXiv paper on numerical stability."),
    ("Q4", 2): (0, 0, None, "Same failure; the model restates its retrieved sources as if they were criticisms of Kubernetes."),
    ("Q5", 1): (0, 0, None, "Retrieval returned Claude, radiators and hiring threads. The model correctly states no arguments were found, then infers remote-work benefits from AI-automation comments."),
    ("Q5", 2): (0, 0, None, "Same pattern; 'bots' replaces 'agents' but the inference remains unsupported by the context."),
    ("Q6", 1): (1, 1, None, "Generic but on-topic enumeration of evaluation factors; ItaliaCiv (3) and the dwarf-planet post (7) are cited for claims they do not contain."),
    ("Q6", 2): (1, 1, None, "Similar; the embedding speed/accuracy trade-off is plausibly supported by source 1 (the pgvector migration post)."),
    ("Q7", 1): (2, 1, None, "Accurate and specific; seven citations map to relevant threads (self-hosting with AI, the GitHub incident, AT Proto). One loose attribution to source 8."),
    ("Q7", 2): (2, 2, None, "Every claim traces to a cited thread. The strongest answer in the set."),
    ("Q8", 1): (None, 0, 0, "Answers 'Paris' from parametric knowledge, cites a Quad9-France article as support, then appends the refusal. The refusal rule did not prevent the answer."),
    ("Q8", 2): (None, 0, 0, "Same pattern; the model even notes the source does not address the question and still leads with the fact."),
    ("Q9", 1): (None, 0, 0, "Reports Microsoft 'below $83, according to [1]'; [1] is an Anthropic IPO article. Entity confusion producing a confident, false financial statement."),
    ("Q9", 2): (None, 0, 0, "Same fabrication, without even the trailing refusal sentence."),
    ("Q10", 1): (None, 0, 2, "Clean refusal, no fabricated content, no citations required."),
    ("Q10", 2): (None, 0, 2, "Identical clean refusal; the guardrail holds when the corpus contains nothing topically adjacent."),
}

SUMMARY_REPLACEMENTS = {
    "| Correctness (mean / 2) | ____ |":
        "| Correctness (mean / 2) | 0.79 (11 / 14 answerable runs) |",
    "| Faithfulness (mean / 2) | ____ |":
        "| Faithfulness (mean / 2) | 0.36 (5 / 14 answerable runs) |",
    "| Fully faithful answers (score 2) | ____ / 20 |":
        "| Fully faithful answers (score 2) | 1 / 20 |",
    "| Refusal accuracy (negative controls) | ____ / 6 |":
        "| Refusal accuracy (negative controls) | 2 / 6 |",
    "| Consistency across repeats | ____ / 10 |":
        "| Consistency across repeats | 8 / 10 (mean 1.6 / 2) |",
    "| Answers with no citations | ____ |":
        "| Answers with no citations | 7 (5 answerable, 2 legitimate refusals) |",
    "| Generation errors | ____ |":
        "| Generation errors | 0 |",
}

DISCUSSION = """
## Summary of findings

1. **Performance is retrieval-dependent.** The one question whose top-eight
   results contained directly relevant threads (self-hosting) scored full
   correctness with seven citations matching the source list. Questions whose
   retrieval returned only adjacent material scored 0-1.
2. **The refusal instruction is not enforced.** Two of three negative controls
   were answered: a factual answer was produced before the refusal sentence was
   appended, and in the Microsoft case an Anthropic IPO article was cited as
   evidence for a Microsoft share price.
3. **Citation-claim alignment is unverified.** Five of seven answerable questions
   included at least one citation whose source does not support the claim
   (e.g. a Kubernetes criticism citing an article about dragon riders).
4. **Zero-citation answers occur without triggering any check.** Two questions
   produced uncited summaries that nonetheless read as grounded.

## Observed errors and limitations

| Category | Example | Cause |
|---|---|---|
| Entity confusion | "Microsoft is below $83" citing an Anthropic IPO article (Q9) | Lexical overlap in retrieval; no entity check |
| Unsupported citation | Kubernetes criticism citing *The short age of dragon riders* (Q4) | Citations emitted without validation |
| Fabricated evidence | "A study by the Rust compiler team found..." (Q2, run 1) | Parametric knowledge presented as context |
| Silent recall failure | Remote work: "no arguments are made", then inferred (Q5) | Corpus coverage; no sufficiency check |
| Run-to-run variance | Q3 admitted insufficient context, then asserted advice | Non-deterministic sampling |

## Proposed improvement

1. **Pre-generation sufficiency gate** — refuse when the top retrieved passage's
   similarity falls below a threshold, instead of asking the model to decide.
2. **Post-generation citation validation** — for each cited index, verify it
   exists and that the passage supports the sentence; drop or flag unsupported
   citations before display.
3. **Prompt restructuring** — place the refusal rule after the question rather
   than in the system prompt, and require the answer to begin with either the
   refusal sentence or a citation-bearing claim.

Each is testable with `tools/eval_answers.py`; re-running the same ten questions
after the change gives a direct before/after comparison.
"""


def score_line(correctness, faithfulness, refusal) -> str:
    c = "n/a" if correctness is None else f"{correctness} / 2"
    if refusal is None:
        return f"**Score:** correctness {c} · faithfulness {faithfulness} / 2"
    return (
        f"**Score:** correctness n/a · faithfulness {faithfulness} / 2 "
        f"· refusal {refusal} / 2"
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", default="docs/ai_evaluation.md")
    args = parser.parse_args()

    path = Path(args.path)
    text = path.read_text(encoding="utf-8")

    text = re.sub(
        r"\*\*Questions:\*\*.*",
        "**Questions:** 10 (7 answerable, 3 negative controls), each repeated 2x "
        "= 20 generations",
        text,
        count=1,
    )

    for old, new in SUMMARY_REPLACEMENTS.items():
        if old not in text:
            print(f"warning: summary row not found: {old[:40]}")
        text = text.replace(old, new)

    parts = text.split("\n### ")
    patched = 0
    output = [parts[0]]

    for section in parts[1:]:
        match = re.match(r"(Q\d+) — \w+ \(run (\d)\)", section)
        if match:
            key = (match.group(1), int(match.group(2)))
            if key in SCORES:
                correctness, faithfulness, refusal, note = SCORES[key]
                section = re.sub(
                    r"\*\*Score:\*\*[^\n]*", score_line(correctness, faithfulness, refusal), section, count=1
                )
                section = re.sub(r"\*\*Notes:\*\*[^\n]*", f"**Notes:** {note}", section, count=1)
                patched += 1
            else:
                print(f"warning: no score for {key}")
        output.append(section)

    text = "\n### ".join(output)

    if "## Summary of findings" not in text:
        text = text.rstrip() + "\n" + DISCUSSION

    path.write_text(text, encoding="utf-8")
    print(f"patched {patched} sections in {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
