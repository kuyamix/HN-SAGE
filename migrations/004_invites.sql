-- migrations/004_invites.sql
-- Single-use invitation tokens.

CREATE TABLE IF NOT EXISTS invites (
    token      TEXT PRIMARY KEY,
    created_by TEXT,
    created_at INTEGER NOT NULL,
    used_at    INTEGER,
    used_by    TEXT
);

CREATE INDEX IF NOT EXISTS idx_invites_used ON invites(used_at);
CREATE INDEX IF NOT EXISTS idx_invites_created ON invites(created_at DESC);
