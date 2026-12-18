"""Migration v7: admin upload inbox for bulk book files."""

UPLOAD_INBOX_MIGRATION = """
CREATE TABLE IF NOT EXISTS upload_inbox (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    file_id     TEXT    NOT NULL,
    file_type   TEXT    NOT NULL,
    file_name   TEXT    NOT NULL DEFAULT '',
    caption     TEXT    NOT NULL DEFAULT '',
    processed   INTEGER NOT NULL DEFAULT 0,
    created_at  TEXT    NOT NULL
);
"""
