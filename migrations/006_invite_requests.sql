-- migrations/006_invite_requests.sql
-- Public access requests, reviewed by an administrator before an invite is issued.

CREATE TABLE IF NOT EXISTS invite_requests (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    email        TEXT NOT NULL,
    status       TEXT NOT NULL DEFAULT 'pending',   -- pending | approved | rejected
    created_at   INTEGER NOT NULL,
    decided_at   INTEGER,
    decided_by   TEXT,
    invite_token TEXT
);

CREATE INDEX IF NOT EXISTS idx_requests_status
    ON invite_requests(status, created_at DESC);

-- Bind an invite to the address it was issued for.
ALTER TABLE invites ADD COLUMN email TEXT;
