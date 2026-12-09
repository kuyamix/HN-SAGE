#!/usr/bin/env python
"""Warehouse analytics for the technical report.

Runs descriptive analytical queries over the star schema and writes
docs/analytics.md with the result tables. Interpretation prompts are left
blank for the author to complete.

    python tools/analytics_findings.py --db data/hn.db --out docs/analytics.md
"""
import argparse
import sqlite3
import statistics
from collections import Counter
from datetime import date
from pathlib import Path


def rows(conn, sql, params=()):
    return conn.execute(sql, params).fetchall()


def pct(part, whole):
    return round(100.0 * part / whole, 1) if whole else 0.0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="data/hn.db")
    parser.add_argument("--out", default="docs/analytics.md")
    args = parser.parse_args()

    conn = sqlite3.connect(args.db)
    conn.row_factory = sqlite3.Row

    total = rows(conn, "SELECT COUNT(*) FROM dw_fact_stories")[0][0]
    authors = rows(conn, "SELECT COUNT(*) FROM dw_dim_author")[0][0]
    span = rows(conn, "SELECT MIN(time_key), MAX(time_key) FROM dw_fact_stories")[0]

    # ---- 1. source comparison -------------------------------------------
    per_source = rows(conn, """
        SELECT ds.source_name,
               COUNT(*)                     AS stories,
               AVG(f.score)                 AS avg_score,
               AVG(f.num_comments)          AS avg_comments
        FROM dw_fact_stories f
        JOIN dw_dim_source ds ON ds.source_key = f.source_key
        GROUP BY ds.source_name
        ORDER BY stories DESC
    """)

    score_by_source, comments_by_source = {}, {}
    for r in rows(conn, """
        SELECT ds.source_name, f.score, f.num_comments
        FROM dw_fact_stories f
        JOIN dw_dim_source ds ON ds.source_key = f.source_key
    """):
        score_by_source.setdefault(r["source_name"], []).append(r["score"] or 0)
        comments_by_source.setdefault(r["source_name"], []).append(r["num_comments"] or 0)

    # ---- 2. engagement concentration ------------------------------------
    comments = sorted(
        (r[0] or 0) for r in rows(conn, "SELECT num_comments FROM dw_fact_stories")
    )
    top_decile_cut = len(comments) - max(1, len(comments) // 10)
    top_decile_comments = sum(comments[top_decile_cut:])
    zero_comment = sum(1 for c in comments if c == 0)

    # ---- 3. author concentration ----------------------------------------
    top_authors = rows(conn, """
        SELECT da.username, COUNT(*) AS stories, SUM(f.score) AS total_score
        FROM dw_fact_stories f
        JOIN dw_dim_author da ON da.author_key = f.author_key
        GROUP BY da.username
        ORDER BY total_score DESC
        LIMIT 10
    """)
    all_scores = rows(conn, "SELECT SUM(score) FROM dw_fact_stories")[0][0] or 0
    top10_score = sum((r["total_score"] or 0) for r in top_authors)

    # ---- 4. temporal distribution ---------------------------------------
    per_day = rows(conn, """
        SELECT dt.year, dt.month, dt.day, COUNT(*) AS n, AVG(f.score) AS avg_score
        FROM dw_fact_stories f
        JOIN dw_dim_time dt ON dt.time_key = f.time_key
        GROUP BY dt.year, dt.month, dt.day
        ORDER BY dt.year, dt.month, dt.day
    """)
    weekdays = Counter()
    for r in per_day:
        try:
            weekdays[date(r["year"], r["month"], r["day"]).strftime("%A")] += r["n"]
        except ValueError:
            continue

    conn.close()

    out = [
        "# Warehouse Analytics",
        "",
        f"Source: `{args.db}` · {total} stories · {authors} distinct authors · "
        f"date keys {span[0]}–{span[1]}",
        "",
        "## 1. Source comparison",
        "",
        "| Source | Stories | Share | Mean score | Median score | Mean comments | Median comments |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in per_source:
        name = r["source_name"]
        out.append(
            f"| {name} | {r['stories']} | {pct(r['stories'], total)}% | "
            f"{r['avg_score']:.1f} | {statistics.median(score_by_source[name]):.1f} | "
            f"{r['avg_comments']:.1f} | {statistics.median(comments_by_source[name]):.1f} |"
        )

    out += [
        "",
        "## 2. Engagement concentration",
        "",
        f"- Total comments across the corpus: {sum(comments)}",
        f"- Stories with zero comments: {zero_comment} ({pct(zero_comment, total)}%)",
        f"- Share of all comments held by the top 10% of stories: "
        f"**{pct(top_decile_comments, sum(comments))}%**",
        f"- Median comments per story: {statistics.median(comments):.1f}, "
        f"maximum: {max(comments)}",
        "",
        "## 3. Author concentration",
        "",
        "| Author | Stories | Total score |",
        "|---|---:|---:|",
    ]
    for r in top_authors:
        out.append(f"| {r['username']} | {r['stories']} | {r['total_score']} |")
    out += [
        "",
        f"Top 10 authors hold **{pct(top10_score, all_scores)}%** of all points "
        f"across {pct(10, authors)}% of the author dimension.",
        "",
        "## 4. Temporal distribution",
        "",
        "| Date | Stories | Mean score |",
        "|---|---:|---:|",
    ]
    for r in per_day:
        out.append(f"| {r['year']}-{r['month']:02d}-{r['day']:02d} | {r['n']} | {r['avg_score']:.1f} |")

    out += [
        "",
        "Weekday distribution: "
        + ", ".join(f"{d} {n}" for d, n in weekdays.most_common()),
        "",
        "## Interpretation",
        "",
        "### Finding 1 — Source mix and engagement",
        "",
        "____ (which source dominates volume, and whether it also dominates "
        "engagement; what this means for the corpus's cross-source claim)",
        "",
        "### Finding 2 — Skew and the choice of summary statistic",
        "",
        "____ (compare mean vs median score and comments; state whether the "
        "distribution is skewed and why the median is the honest summary; "
        "this is the analytical decision the project makes)",
        "",
        "### Finding 3 — Author concentration",
        "",
        "____ (does a small group of submitters dominate; what that implies for "
        "any per-author analysis or ranking)",
        "",
        "### Finding 4 — Temporal distribution",
        "",
        "____ (how many distinct days the corpus spans; whether scores vary by "
        "day; what this means for any trend claim)",
        "",
        "### Decision supported",
        "",
        "____ (one sentence: what decision these findings support — e.g. ingest "
        "more from the minority source before making cross-source comparisons, "
        "or report medians rather than means on the dashboard)",
        "",
    ]

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text("\n".join(out), encoding="utf-8")
    print(f"wrote {args.out}")
    for line in out:
        if line.startswith("- ") or line.startswith("Top 10"):
            print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
