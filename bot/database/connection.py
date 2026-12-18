"""Async-friendly SQLite connection wrapper.

SQLite calls are executed in a worker thread (``asyncio.to_thread``) and writes
are serialized with an ``asyncio.Lock``. A fresh short-lived connection is used
per operation, which keeps things safe on Android/Termux where long-lived
processes can be interrupted.
"""

from __future__ import annotations

import asyncio
import logging
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Sequence

from .schema import MIGRATIONS

logger = logging.getLogger(__name__)


class Database:
    def __init__(self, path: Path, backups_dir: Path | None = None) -> None:
        self.path = Path(path)
        self.backups_dir = Path(backups_dir) if backups_dir else self.path.parent / "backups"
        self._write_lock = asyncio.Lock()

    # ------------------------------------------------------------------ setup
    def _connect(self) -> sqlite3.Connection:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.path, timeout=30)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA busy_timeout=30000")
        conn.execute("PRAGMA synchronous=NORMAL")
        return conn

    async def initialize(self) -> None:
        """Create the database and apply pending migrations.

        A backup is taken automatically when an existing database needs a
        schema upgrade.
        """
        await asyncio.to_thread(self._initialize_sync)

    def _initialize_sync(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        had_data = self.path.exists() and self.path.stat().st_size > 0
        conn = self._connect()
        try:
            current = int(conn.execute("PRAGMA user_version").fetchone()[0])
            if had_data and current < len(MIGRATIONS):
                stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
                backup_path = self.backups_dir / f"pre_migration_v{current}_{stamp}.db"
                self._backup_sync(backup_path)
                logger.info("Schema upgrade %s -> %s. Backup: %s", current, len(MIGRATIONS), backup_path)

            for version in range(current + 1, len(MIGRATIONS) + 1):
                script = MIGRATIONS[version - 1]
                conn.executescript(script)
                conn.execute(f"PRAGMA user_version={version}")
                conn.commit()
                logger.info("Applied database migration v%s", version)
        finally:
            conn.close()

    # ------------------------------------------------------------------ write
    async def execute(self, sql: str, params: Iterable[Any] = ()) -> int:
        """Run an INSERT/UPDATE/DELETE. Returns lastrowid (or 0)."""
        async with self._write_lock:
            return await asyncio.to_thread(self._execute_sync, sql, tuple(params))

    def _execute_sync(self, sql: str, params: Sequence[Any]) -> int:
        conn = self._connect()
        try:
            cursor = conn.execute(sql, params)
            conn.commit()
            return int(cursor.lastrowid or cursor.rowcount or 0)
        finally:
            conn.close()

    async def execute_many(self, sql: str, rows: Sequence[Sequence[Any]]) -> None:
        async with self._write_lock:
            await asyncio.to_thread(self._execute_many_sync, sql, rows)

    def _execute_many_sync(self, sql: str, rows: Sequence[Sequence[Any]]) -> None:
        conn = self._connect()
        try:
            conn.executemany(sql, rows)
            conn.commit()
        finally:
            conn.close()

    # ------------------------------------------------------------------- read
    async def fetchone(self, sql: str, params: Iterable[Any] = ()) -> dict[str, Any] | None:
        row = await asyncio.to_thread(self._fetchone_sync, sql, tuple(params))
        return row

    def _fetchone_sync(self, sql: str, params: Sequence[Any]) -> dict[str, Any] | None:
        conn = self._connect()
        try:
            row = conn.execute(sql, params).fetchone()
            return dict(row) if row is not None else None
        finally:
            conn.close()

    async def fetchall(self, sql: str, params: Iterable[Any] = ()) -> list[dict[str, Any]]:
        return await asyncio.to_thread(self._fetchall_sync, sql, tuple(params))

    def _fetchall_sync(self, sql: str, params: Sequence[Any]) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            return [dict(row) for row in conn.execute(sql, params).fetchall()]
        finally:
            conn.close()

    async def scalar(self, sql: str, params: Iterable[Any] = ()) -> Any:
        row = await self.fetchone(sql, params)
        if not row:
            return None
        return next(iter(row.values()))

    # ---------------------------------------------------------------- backups
    async def backup_to(self, destination: Path) -> Path:
        destination = Path(destination)
        await asyncio.to_thread(self._backup_sync, destination)
        return destination

    def _backup_sync(self, destination: Path) -> None:
        destination.parent.mkdir(parents=True, exist_ok=True)
        source_conn = sqlite3.connect(self.path, timeout=30)
        dest_conn = sqlite3.connect(destination)
        try:
            source_conn.backup(dest_conn)
        finally:
            dest_conn.close()
            source_conn.close()

    async def close(self) -> None:
        """No persistent connection is kept, so there is nothing to close."""
        return None
