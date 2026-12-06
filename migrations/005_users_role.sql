-- migrations/005_users_role.sql
ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'member';
