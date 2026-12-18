"""Versioned SQLite schema migrations.

Never edit an already-released migration. Add a new string to MIGRATIONS
instead; ``Database.initialize`` applies pending migrations in order inside a
transaction and stores the version in ``PRAGMA user_version``.
"""

from .books_migration import BOOKS_MIGRATION
from .upload_inbox_migration import UPLOAD_INBOX_MIGRATION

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
    # v2 - AI assistant, projects and OpenCode tasks
    """
    CREATE TABLE IF NOT EXISTS ai_messages (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        tg_id       INTEGER NOT NULL,
        role        TEXT    NOT NULL,
        content     TEXT    NOT NULL,
        provider    TEXT,
        model       TEXT,
        created_at  TEXT    NOT NULL
    );

    CREATE INDEX IF NOT EXISTS idx_ai_messages_user ON ai_messages(tg_id, id);

    CREATE TABLE IF NOT EXISTS projects (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        name            TEXT    NOT NULL UNIQUE,
        path            TEXT    NOT NULL UNIQUE,
        description     TEXT    NOT NULL DEFAULT '',
        opencode_session TEXT,
        created_by      INTEGER,
        created_at      TEXT    NOT NULL,
        updated_at      TEXT    NOT NULL
    );

    CREATE INDEX IF NOT EXISTS idx_projects_name ON projects(name);

    CREATE TABLE IF NOT EXISTS user_prefs (
        tg_id             INTEGER PRIMARY KEY,
        ai_provider       TEXT,
        ai_model          TEXT,
        active_project_id INTEGER REFERENCES projects(id) ON DELETE SET NULL,
        updated_at        TEXT    NOT NULL
    );

    CREATE TABLE IF NOT EXISTS tasks (
        id               INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id       INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
        chat_id          INTEGER,
        user_id          INTEGER,
        prompt           TEXT    NOT NULL,
        status           TEXT    NOT NULL DEFAULT 'queued',
        attempts         INTEGER NOT NULL DEFAULT 0,
        max_attempts     INTEGER NOT NULL DEFAULT 2,
        opencode_session TEXT,
        result           TEXT,
        error            TEXT,
        created_at       TEXT    NOT NULL,
        started_at       TEXT,
        finished_at      TEXT,
        updated_at       TEXT    NOT NULL
    );

    CREATE INDEX IF NOT EXISTS idx_tasks_status  ON tasks(status, id);
    CREATE INDEX IF NOT EXISTS idx_tasks_project ON tasks(project_id, id);
    """,
    # v3 - featured file shown to users via a button
    """
    CREATE TABLE IF NOT EXISTS featured_files (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        name        TEXT    NOT NULL,
        file_id     TEXT    NOT NULL,
        file_type   TEXT    NOT NULL,
        caption     TEXT    NOT NULL DEFAULT '',
        updated_by  INTEGER,
        updated_at  TEXT    NOT NULL
    );
    """,
    # v4 - custom buttons shown in the user main menu
    """
    CREATE TABLE IF NOT EXISTS custom_buttons (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        label         TEXT    NOT NULL,
        text          TEXT    NOT NULL,
        callback_data TEXT,
        position      INTEGER NOT NULL DEFAULT 0,
        created_by    INTEGER,
        created_at    TEXT    NOT NULL,
        updated_at    TEXT    NOT NULL
    );
    """,
    # v5 - button options (sub-items) and file attachments for buttons
    """
    ALTER TABLE custom_buttons ADD COLUMN file_id TEXT;
    ALTER TABLE custom_buttons ADD COLUMN file_type TEXT;
    CREATE TABLE IF NOT EXISTS button_options (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        button_id   INTEGER NOT NULL REFERENCES custom_buttons(id) ON DELETE CASCADE,
        label       TEXT    NOT NULL,
        text        TEXT    NOT NULL,
        file_id     TEXT,
        file_type   TEXT,
        position    INTEGER NOT NULL DEFAULT 0,
        created_at  TEXT    NOT NULL,
        updated_at  TEXT    NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_button_options_button ON button_options(button_id, position);
    """,
    # v6 - novels and books library
    BOOKS_MIGRATION,
    # v7 - admin upload inbox
    UPLOAD_INBOX_MIGRATION,
]

SCHEMA_VERSION = len(MIGRATIONS)
