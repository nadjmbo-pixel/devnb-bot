"""SQLite backups with rotation."""

from __future__ import annotations

import asyncio
import logging
import re
from datetime import datetime, timezone
from pathlib import Path

from bot.database import Database

logger = logging.getLogger(__name__)


class BackupService:
    def __init__(self, db: Database, backups_dir: Path, keep: int = 10) -> None:
        self.db = db
        self.backups_dir = Path(backups_dir)
        self.keep = max(1, keep)

    async def create(self, label: str = "manual") -> Path:
        self.backups_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        safe_label = re.sub(r"[^A-Za-z0-9_-]+", "_", label).strip("_")[:40] or "backup"
        path = self.backups_dir / f"{safe_label}_{stamp}.db"
        await self.db.backup_to(path)
        await self.prune()
        logger.info("Backup created: %s", path)
        return path

    async def list_backups(self, limit: int = 5) -> list[Path]:
        files = await asyncio.to_thread(self._list_sync)
        return files[:limit]

    def _list_sync(self) -> list[Path]:
        if not self.backups_dir.exists():
            return []
        files = [p for p in self.backups_dir.glob("*.db") if p.is_file()]
        return sorted(files, key=lambda p: p.stat().st_mtime, reverse=True)

    async def prune(self) -> None:
        await asyncio.to_thread(self._prune_sync)

    def _prune_sync(self) -> None:
        files = self._list_sync()
        for old in files[self.keep :]:
            try:
                old.unlink()
                logger.info("Pruned old backup: %s", old)
            except OSError as exc:
                logger.warning("Could not remove backup %s: %s", old, exc)
