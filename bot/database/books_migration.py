"""Database schema migration v6: books library."""

# This is added as a new migration string appended to MIGRATIONS in schema.py.
BOOKS_MIGRATION = """
CREATE TABLE IF NOT EXISTS books (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    title           TEXT    NOT NULL,
    author          TEXT    NOT NULL,
    category        TEXT    NOT NULL DEFAULT 'أدبي',
    year            INTEGER,
    pages           INTEGER,
    rating          REAL    NOT NULL DEFAULT 0,
    description     TEXT    NOT NULL DEFAULT '',
    cover_url       TEXT,
    read_url        TEXT,
    file_id         TEXT,
    file_type       TEXT,
    famous          INTEGER NOT NULL DEFAULT 0,
    sort_order      INTEGER NOT NULL DEFAULT 0,
    created_at      TEXT    NOT NULL,
    updated_at      TEXT    NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_books_category ON books(category);
CREATE INDEX IF NOT EXISTS idx_books_title ON books(title);
CREATE INDEX IF NOT EXISTS idx_books_author ON books(author);
CREATE INDEX IF NOT EXISTS idx_books_famous ON books(famous);
"""
