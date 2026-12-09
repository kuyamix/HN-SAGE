-- migrations/008_etl_runs.sql
-- Audit trail for ETL executions: row counts, rejects and duration per run.

CREATE TABLE IF NOT EXISTS dw_etl_runs (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at    INTEGER NOT NULL,
    finished_at   INTEGER,
    duration_ms   INTEGER,
    stories_read  INTEGER,
    facts_written INTEGER,
    rejected      INTEGER,
    dimensions    TEXT
);

CREATE INDEX IF NOT EXISTS idx_etl_runs_started
    ON dw_etl_runs(started_at DESC);
