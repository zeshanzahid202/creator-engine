-- Migration 005: Security & Authentication Hardening (Week 1, Day 3)
-- Adds Argon2id password_hash and is_active flag on profiles plus revoked_tokens for JWT invalidation.

ALTER TABLE profiles ADD COLUMN password_hash VARCHAR(512);
ALTER TABLE profiles ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT 1;

CREATE TABLE IF NOT EXISTS revoked_tokens (
    jti VARCHAR(64) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    expires_at TIMESTAMP NOT NULL,
    revoked_at TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_revoked_tokens_user ON revoked_tokens(user_id);
