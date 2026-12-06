-- migrations/007_usage.sql
-- Per-call usage log backing both quota enforcement and analytics.

CREATE TABLE IF NOT EXISTS usage_events (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    username   TEXT NOT NULL,
    endpoint   TEXT NOT NULL,          -- 'ask' | 'summarize'
    created_at INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_usage_user_time
    ON usage_events(username, created_at DESC);

CREATE INDEX IF NOT EXISTS idx_usage_time
    ON usage_events(created_at DESC);
