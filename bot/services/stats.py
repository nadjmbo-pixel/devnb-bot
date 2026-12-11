"""Dashboard statistics."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from bot.database import EventRepository, FeatureRepository, UserRepository
from bot.utils.formatting import utcnow


class StatsService:
    def __init__(
        self,
        users: UserRepository,
        events: EventRepository,
        features: FeatureRepository,
        db_path: Path,
        started_at: datetime,
        timezone_name: str = "Asia/Riyadh",
    ) -> None:
        self.users = users
        self.events = events
        self.features = features
        self.db_path = Path(db_path)
        self.started_at = started_at
        try:
            self.tz = ZoneInfo(timezone_name)
        except (ZoneInfoNotFoundError, ValueError):
            self.tz = timezone.utc

    def _today_start_iso(self) -> str:
        now_local = utcnow().astimezone(self.tz)
        start_local = now_local.replace(hour=0, minute=0, second=0, microsecond=0)
        return start_local.astimezone(timezone.utc).isoformat(timespec="seconds")

    async def dashboard(self) -> dict[str, object]:
        day_start = self._today_start_iso()
        db_size = 0
        try:
            db_size = self.db_path.stat().st_size
        except OSError:
            db_size = 0

        return {
            "users": await self.users.count(),
            "new_today": await self.users.count_since(day_start),
            "active_today": await self.users.count_active_since(day_start),
            "banned": await self.users.count_banned(),
            "messages": await self.users.total_messages(),
            "errors": await self.events.count(["ERROR"]),
            "warnings": await self.events.count(["WARNING"]),
            "db_size": db_size,
            "uptime": (utcnow() - self.started_at).total_seconds(),
            "features": await self.features.all(),
        }
