# src/scripts/etl.py
"""Star-schema ETL: operational tables -> analytic warehouse."""
import logging
from datetime import datetime, timezone

from src.db import get_db

log = logging.getLogger("etl")


def run_etl() -> None:
    log.info("Starting ETL pipeline...")

    with get_db() as conn:
        stories = conn.execute("SELECT * FROM stories").fetchall()
        log.info("Extracted %d stories from the operational database.", len(stories))

        if not stories:
            log.warning("No stories to transform; warehouse left unchanged.")
            return

        for s in stories:
            # Dim time. Missing or zero timestamps land on 1970-01-01 rather
            # than raising inside the loop and aborting the whole run.
            published = s["time"] or 0
            dt = datetime.fromtimestamp(published, tz=timezone.utc)
            time_key = int(dt.strftime("%Y%m%d"))
            conn.execute(
                "INSERT OR IGNORE INTO dw_dim_time (time_key, year, month, day) "
                "VALUES (?, ?, ?, ?)",
                (time_key, dt.year, dt.month, dt.day),
            )

            # Dim source
            source_name = s["source_id"] or "hn"
            conn.execute(
                "INSERT OR IGNORE INTO dw_dim_source (source_name) VALUES (?)",
                (source_name,),
            )
            source_key = conn.execute(
                "SELECT source_key FROM dw_dim_source WHERE source_name = ?",
                (source_name,),
            ).fetchone()[0]

            # Dim author
            author = s["by"] or "unknown"
            conn.execute(
                "INSERT OR IGNORE INTO dw_dim_author (username) VALUES (?)", (author,)
            )
            author_key = conn.execute(
                "SELECT author_key FROM dw_dim_author WHERE username = ?", (author,)
            ).fetchone()[0]

            # Fact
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

    log.info("ETL pipeline completed successfully. Warehouse is updated.")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    run_etl()
