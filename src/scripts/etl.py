# src/scripts/etl.py
"""Star-schema ETL with data-quality validation and an audit log."""
import json
import logging
import time
from datetime import datetime, timezone

from src.db import get_db, migrate

log = logging.getLogger("etl")

MAX_LOGGED_REJECTS = 10


def validate(stories) -> tuple[list, list]:
    """Split rows into valid stories and rejects with a reason for each."""
    valid, rejects, seen = [], [], set()

    for story in stories:
        story_id = story["id"]

        if not story_id:
            rejects.append((story_id, "missing id"))
            continue
        if story_id in seen:
            rejects.append((story_id, "duplicate id"))
            continue
        if not (story["title"] or "").strip():
            rejects.append((story_id, "missing title"))
            continue
        if not story["time"]:
            rejects.append((story_id, "missing timestamp"))
            continue

        seen.add(story_id)
        valid.append(story)

    return valid, rejects


def run_etl() -> dict:
    """Extract operational stories, load the warehouse, and record the run."""
    migrate()

    started = time.time()
    started_at = int(started)
    log.info("Starting ETL pipeline...")

    summary = {
        "stories_read": 0,
        "facts_written": 0,
        "rejected": 0,
        "orphans": 0,
        "dimensions": {},
        "duration_ms": 0,
    }

    with get_db() as conn:
        stories = conn.execute("SELECT * FROM stories").fetchall()
        summary["stories_read"] = len(stories)
        log.info("Extracted %d stories from the operational database.", len(stories))

        valid, rejects = validate(stories)
        summary["rejected"] = len(rejects)

        for story_id, reason in rejects[:MAX_LOGGED_REJECTS]:
            log.warning("Rejected story %s: %s", story_id, reason)
        if len(rejects) > MAX_LOGGED_REJECTS:
            log.warning("... and %d further rejected rows", len(rejects) - MAX_LOGGED_REJECTS)

        for s in valid:
            published = s["time"] or 0
            moment = datetime.fromtimestamp(published, tz=timezone.utc)
            time_key = int(moment.strftime("%Y%m%d"))

            conn.execute(
                "INSERT OR IGNORE INTO dw_dim_time (time_key, year, month, day) "
                "VALUES (?, ?, ?, ?)",
                (time_key, moment.year, moment.month, moment.day),
            )

            source_name = s["source_id"] or "hn"
            conn.execute(
                "INSERT OR IGNORE INTO dw_dim_source (source_name) VALUES (?)",
                (source_name,),
            )
            source_key = conn.execute(
                "SELECT source_key FROM dw_dim_source WHERE source_name = ?",
                (source_name,),
            ).fetchone()[0]

            author = s["by"] or "unknown"
            conn.execute(
                "INSERT OR IGNORE INTO dw_dim_author (username) VALUES (?)", (author,)
            )
            author_key = conn.execute(
                "SELECT author_key FROM dw_dim_author WHERE username = ?", (author,)
            ).fetchone()[0]

            conn.execute(
                """
                INSERT OR REPLACE INTO dw_fact_stories
                (story_id, source_key, author_key, time_key, title, score, num_comments)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    s["id"], source_key, author_key, time_key,
                    s["title"], s["score"], s["descendants"],
                ),
            )

        # Data-quality checks after loading.
        summary["facts_written"] = conn.execute(
            "SELECT COUNT(*) FROM dw_fact_stories"
        ).fetchone()[0]

        summary["orphans"] = conn.execute(
            """
            SELECT COUNT(*)
            FROM dw_fact_stories f
            LEFT JOIN dw_dim_source ds ON ds.source_key = f.source_key
            LEFT JOIN dw_dim_author da ON da.author_key = f.author_key
            LEFT JOIN dw_dim_time   dt ON dt.time_key   = f.time_key
            WHERE ds.source_key IS NULL
               OR da.author_key IS NULL
               OR dt.time_key   IS NULL
            """
        ).fetchone()[0]

        summary["dimensions"] = {
            "sources": conn.execute("SELECT COUNT(*) FROM dw_dim_source").fetchone()[0],
            "authors": conn.execute("SELECT COUNT(*) FROM dw_dim_author").fetchone()[0],
            "dates": conn.execute("SELECT COUNT(*) FROM dw_dim_time").fetchone()[0],
        }

        summary["duration_ms"] = int((time.time() - started) * 1000)

        conn.execute(
            """
            INSERT INTO dw_etl_runs
            (started_at, finished_at, duration_ms, stories_read, facts_written, rejected, dimensions)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                started_at,
                int(time.time()),
                summary["duration_ms"],
                summary["stories_read"],
                summary["facts_written"],
                summary["rejected"],
                json.dumps(summary["dimensions"]),
            ),
        )

    if summary["orphans"]:
        log.error("Referential integrity violated: %d fact rows have no dimension", summary["orphans"])
    else:
        log.info("Referential integrity check passed (0 orphaned facts).")

    log.info(
        "ETL complete: read %d, rejected %d, facts %d, dimensions %s, %d ms",
        summary["stories_read"], summary["rejected"], summary["facts_written"],
        summary["dimensions"], summary["duration_ms"],
    )
    return summary


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    run_etl()
