"""Task persistence for OpenCode agent jobs."""

from __future__ import annotations

from typing import Any

from bot.utils.formatting import utcnow_iso

from .connection import Database

STATUS_QUEUED = "queued"
STATUS_RUNNING = "running"
STATUS_COMPLETED = "completed"
STATUS_FAILED = "failed"
STATUS_CANCELLED = "cancelled"

ALL_STATUSES = (
    STATUS_QUEUED,
    STATUS_RUNNING,
    STATUS_COMPLETED,
    STATUS_FAILED,
    STATUS_CANCELLED,
)


class TaskRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    async def create(
        self,
        project_id: int,
        prompt: str,
        *,
        chat_id: int | None = None,
        user_id: int | None = None,
        max_attempts: int = 2,
    ) -> int:
        now = utcnow_iso()
        return await self.db.execute(
            "INSERT INTO tasks (project_id, chat_id, user_id, prompt, status, attempts, "
            "max_attempts, created_at, updated_at) VALUES (?, ?, ?, ?, ?, 0, ?, ?, ?)",
            (
                project_id,
                chat_id,
                user_id,
                prompt,
                STATUS_QUEUED,
                max(1, int(max_attempts)),
                now,
                now,
            ),
        )

    async def get(self, task_id: int) -> dict[str, Any] | None:
        return await self.db.fetchone(
            "SELECT tasks.*, projects.name AS project_name, projects.path AS project_path "
            "FROM tasks LEFT JOIN projects ON projects.id = tasks.project_id WHERE tasks.id = ?",
            (task_id,),
        )

    async def list(
        self,
        *,
        status: str | None = None,
        project_id: int | None = None,
        limit: int = 10,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if status:
            clauses.append("tasks.status = ?")
            params.append(status)
        if project_id:
            clauses.append("tasks.project_id = ?")
            params.append(project_id)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        params.extend([max(1, int(limit)), max(0, int(offset))])
        return await self.db.fetchall(
            "SELECT tasks.*, projects.name AS project_name FROM tasks "
            f"LEFT JOIN projects ON projects.id = tasks.project_id {where} "
            "ORDER BY tasks.id DESC LIMIT ? OFFSET ?",
            params,
        )

    async def next_queued(self) -> dict[str, Any] | None:
        return await self.db.fetchone(
            "SELECT tasks.*, projects.name AS project_name, projects.path AS project_path "
            "FROM tasks LEFT JOIN projects ON projects.id = tasks.project_id "
            "WHERE tasks.status = ? ORDER BY tasks.id ASC LIMIT 1",
            (STATUS_QUEUED,),
        )

    async def counts(self) -> dict[str, int]:
        rows = await self.db.fetchall("SELECT status, COUNT(*) AS total FROM tasks GROUP BY status")
        result = {status: 0 for status in ALL_STATUSES}
        for row in rows:
            result[str(row["status"])] = int(row["total"])
        result["total"] = sum(result[status] for status in ALL_STATUSES)
        return result

    async def active_for_chat(self, chat_id: int) -> dict[str, Any] | None:
        return await self.db.fetchone(
            "SELECT * FROM tasks WHERE chat_id = ? AND status IN (?, ?) "
            "ORDER BY id ASC LIMIT 1",
            (chat_id, STATUS_QUEUED, STATUS_RUNNING),
        )

    async def mark_running(self, task_id: int, session_id: str | None = None) -> None:
        now = utcnow_iso()
        await self.db.execute(
            "UPDATE tasks SET status = ?, attempts = attempts + 1, opencode_session = "
            "COALESCE(?, opencode_session), started_at = COALESCE(started_at, ?), "
            "updated_at = ?, error = NULL WHERE id = ?",
            (STATUS_RUNNING, session_id, now, now, task_id),
        )

    async def mark_completed(self, task_id: int, result: str) -> None:
        now = utcnow_iso()
        await self.db.execute(
            "UPDATE tasks SET status = ?, result = ?, error = NULL, finished_at = ?, "
            "updated_at = ? WHERE id = ?",
            (STATUS_COMPLETED, result, now, now, task_id),
        )

    async def mark_failed(self, task_id: int, error: str) -> None:
        now = utcnow_iso()
        await self.db.execute(
            "UPDATE tasks SET status = ?, error = ?, finished_at = ?, updated_at = ? WHERE id = ?",
            (STATUS_FAILED, error[:4000], now, now, task_id),
        )

    async def requeue(self, task_id: int) -> None:
        now = utcnow_iso()
        await self.db.execute(
            "UPDATE tasks SET status = ?, error = NULL, finished_at = NULL, updated_at = ? "
            "WHERE id = ?",
            (STATUS_QUEUED, now, task_id),
        )

    async def reset_for_retry(self, task_id: int) -> None:
        now = utcnow_iso()
        await self.db.execute(
            "UPDATE tasks SET status = ?, attempts = 0, result = NULL, error = NULL, "
            "finished_at = NULL, updated_at = ? WHERE id = ?",
            (STATUS_QUEUED, now, task_id),
        )

    async def mark_cancelled(self, task_id: int, note: str = "Cancelled by admin") -> None:
        now = utcnow_iso()
        await self.db.execute(
            "UPDATE tasks SET status = ?, error = ?, finished_at = ?, updated_at = ? WHERE id = ?",
            (STATUS_CANCELLED, note[:500], now, now, task_id),
        )

    async def set_result(self, task_id: int, result: str) -> None:
        await self.db.execute(
            "UPDATE tasks SET result = ?, updated_at = ? WHERE id = ?",
            (result[:12000], utcnow_iso(), task_id),
        )

    async def recover_running(self) -> int:
        """Called once at startup: interrupted runs are retried or failed."""
        now = utcnow_iso()
        exhausted = await self.db.execute(
            "UPDATE tasks SET status = ?, error = ?, finished_at = ?, updated_at = ? "
            "WHERE status = ? AND attempts >= max_attempts",
            (
                STATUS_FAILED,
                "The bot restarted while this task was running.",
                now,
                now,
                STATUS_RUNNING,
            ),
        )
        recovered = await self.db.execute(
            "UPDATE tasks SET status = ?, error = NULL, finished_at = NULL, updated_at = ? "
            "WHERE status = ?",
            (STATUS_QUEUED, now, STATUS_RUNNING),
        )
        return int(exhausted or 0) + int(recovered or 0)

    async def delete(self, task_id: int) -> int:
        return await self.db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
