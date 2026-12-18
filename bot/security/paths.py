"""Project path validation.

The OpenCode integration can start an agent inside a directory, which is the
most powerful capability of the bot. Never trust a path coming from Telegram:
every path is resolved (symlinks included) and must live inside one of the
allow-listed roots configured with ``ALLOWED_PROJECT_ROOTS``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

# Names that must never be registered as a project, even when they happen to
# live under an allowed root.
SENSITIVE_NAMES = frozenset(
    {
        ".ssh",
        ".gnupg",
        ".config",
        ".local",
        ".env",
        ".git",
        "node_modules",
        "__pycache__",
        "proc",
        "sys",
        "dev",
        "etc",
        "boot",
        "root",
        "tmp",
    }
)


class PathValidationError(ValueError):
    """Raised when a requested project path is not acceptable."""


def _clean_roots(roots: Iterable[Path | str]) -> list[Path]:
    cleaned: list[Path] = []
    for root in roots:
        path = Path(root).expanduser()
        try:
            path = path.resolve()
        except OSError:
            continue
        if path not in cleaned:
            cleaned.append(path)
    return cleaned


def is_within(path: Path, root: Path) -> bool:
    """True when *path* is *root* or one of its descendants (both resolved)."""
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def resolve_project_path(
    raw: str | Path,
    roots: Iterable[Path | str],
    *,
    must_exist: bool = True,
) -> Path:
    """Resolve and validate a project directory.

    Raises:
        PathValidationError: with a short, user-safe reason.
    """
    text = str(raw or "").strip().strip("`'\"")
    if not text:
        raise PathValidationError("empty")
    if "\x00" in text:
        raise PathValidationError("invalid")
    if len(text) > 500:
        raise PathValidationError("too_long")

    allowed = _clean_roots(roots)
    if not allowed:
        raise PathValidationError("no_roots")

    candidate = Path(text).expanduser()
    if not candidate.is_absolute():
        raise PathValidationError("not_absolute")

    try:
        resolved = candidate.resolve()
    except OSError as exc:  # broken symlink loop, permission problem...
        raise PathValidationError(f"unresolvable: {exc}") from exc

    if resolved.name in SENSITIVE_NAMES or resolved.name.startswith("."):
        raise PathValidationError("sensitive")

    if not any(is_within(resolved, root) for root in allowed):
        raise PathValidationError("outside_roots")

    # The allow-listed root itself is a container, not a project.
    if any(resolved == root for root in allowed):
        raise PathValidationError("is_root")

    if must_exist:
        if not resolved.exists():
            raise PathValidationError("missing")
        if not resolved.is_dir():
            raise PathValidationError("not_directory")

    return resolved
