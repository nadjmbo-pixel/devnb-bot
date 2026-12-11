"""Versioned SQLite schema migrations.

Never edit an already-released migration. Add a new string to MIGRATIONS
instead; ``Database.initialize`` applies pending migrations in order inside a
transaction and stores the version in ``PRAGMA user_version``.
"""

MIGRATIONS: list[str] = [
    # v1 - initial schema
    """
    CREATE TABLE IF NOT EXISTS users (
        tg_id           INTEGER PRIMARY KEY,
        username        TEXT,
        first_name      TEXT,
        last_name       TEXT,
        language        TEXT    NOT NULL DEFAULT 'ar',
        is_banned       INTEGER NOT NULL DEFAULT 0,
        notifications   INTEGER NOT NULL DEFAULT 1,
        message_count   INTEGER NOT NULL DEFAULT 0,
        created_at      TEXT    NOT NULL,
        last_seen_at    TEXT    NOT NULL
    );

    CREATE INDEX IF NOT EXISTS idx_users_last_seen ON users(last_seen_at);
    CREATE INDEX IF NOT EXISTS idx_users_banned    ON users(is_banned);

    CREATE TABLE IF NOT EXISTS events (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        level       TEXT    NOT NULL,
        category    TEXT    NOT NULL,
        message     TEXT    NOT NULL,
        user_id     INTEGER,
        created_at  TEXT    NOT NULL
    );

    CREATE INDEX IF NOT EXISTS idx_events_created ON events(created_at);
    CREATE INDEX IF NOT EXISTS idx_events_level   ON events(level);

    CREATE TABLE IF NOT EXISTS feature_flags (
        key         TEXT PRIMARY KEY,
        enabled     INTEGER NOT NULL DEFAULT 1,
        description TEXT    NOT NULL DEFAULT '',
        updated_at  TEXT    NOT NULL
    );

    CREATE TABLE IF NOT EXISTS broadcasts (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        admin_id    INTEGER NOT NULL,
        text        TEXT    NOT NULL,
        sent        INTEGER NOT NULL DEFAULT 0,
        failed      INTEGER NOT NULL DEFAULT 0,
        status      TEXT    NOT NULL DEFAULT 'pending',
        created_at  TEXT    NOT NULL,
        finished_at TEXT
    );
    """,
]

SCHEMA_VERSION = len(MIGRATIONS)
