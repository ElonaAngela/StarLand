CREATE TABLE IF NOT EXISTS guild_settings (
 guild_id BIGINT NOT NULL, setting_key TEXT NOT NULL, setting_value TEXT NOT NULL,
 PRIMARY KEY(guild_id, setting_key)
);
CREATE TABLE IF NOT EXISTS temporary_voices (
 channel_id BIGINT PRIMARY KEY, guild_id BIGINT NOT NULL, owner_id BIGINT NOT NULL,
 created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS member_levels (
 guild_id BIGINT NOT NULL, user_id BIGINT NOT NULL, xp BIGINT NOT NULL DEFAULT 0,
 level INTEGER NOT NULL DEFAULT 0, last_xp_at DOUBLE PRECISION NOT NULL DEFAULT 0,
 PRIMARY KEY(guild_id,user_id)
);
CREATE TABLE IF NOT EXISTS star_balances (
 guild_id BIGINT NOT NULL, user_id BIGINT NOT NULL, balance BIGINT NOT NULL DEFAULT 0,
 last_daily DATE, last_weekly DATE, PRIMARY KEY(guild_id,user_id)
);
CREATE TABLE IF NOT EXISTS moderation_cases (
 id BIGSERIAL PRIMARY KEY, guild_id BIGINT NOT NULL, user_id BIGINT NOT NULL,
 moderator_id BIGINT NOT NULL, action TEXT NOT NULL, reason TEXT,
 created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS tickets (
 channel_id BIGINT PRIMARY KEY, guild_id BIGINT NOT NULL, opener_id BIGINT NOT NULL,
 claimed_by BIGINT, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS suggestions (
 id BIGSERIAL PRIMARY KEY, guild_id BIGINT NOT NULL, user_id BIGINT NOT NULL,
 message TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending', message_id BIGINT,
 created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_cases_guild_user ON moderation_cases(guild_id,user_id);
