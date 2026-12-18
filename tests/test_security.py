from __future__ import annotations

from pathlib import Path

import pytest

from bot.security.paths import PathValidationError, resolve_project_path
from bot.security.redact import redact_secrets


def _reason(raw: str | Path, roots, **kwargs) -> str:
    with pytest.raises(PathValidationError) as excinfo:
        resolve_project_path(raw, roots, **kwargs)
    return str(excinfo.value)


def test_valid_project_inside_root(tmp_path: Path) -> None:
    root = tmp_path / "projects"
    project = root / "app"
    project.mkdir(parents=True)
    assert resolve_project_path(str(project), (root,)) == project.resolve()
    assert resolve_project_path(project, (root,)) == project.resolve()


def test_rejects_relative_empty_and_too_long(tmp_path: Path) -> None:
    assert _reason("relative/path", (tmp_path,)) == "not_absolute"
    assert _reason("   ", (tmp_path,)) == "empty"
    assert _reason("x" * 600, (tmp_path,)).startswith("too_long")


def test_rejects_root_itself(tmp_path: Path) -> None:
    root = tmp_path / "projects"
    root.mkdir()
    assert _reason(root, (root,)) == "is_root"


def test_rejects_outside_and_parent_traversal(tmp_path: Path) -> None:
    root = tmp_path / "root"
    outside = tmp_path / "outside"
    root.mkdir()
    outside.mkdir()
    assert _reason(outside, (root,)) == "outside_roots"
    assert _reason(root / ".." / "outside", (root,)) == "outside_roots"


def test_rejects_symlink_escape(tmp_path: Path) -> None:
    root = tmp_path / "root"
    outside = tmp_path / "outside"
    root.mkdir()
    outside.mkdir()
    link = root / "link"
    link.symlink_to(outside, target_is_directory=True)
    assert _reason(link, (root,)) == "outside_roots"


def test_rejects_sensitive_names(tmp_path: Path) -> None:
    root = tmp_path / "root"
    (root / ".ssh").mkdir(parents=True)
    (root / ".hidden").mkdir()
    (root / "node_modules").mkdir()
    assert _reason(root / ".ssh", (root,)) == "sensitive"
    assert _reason(root / ".hidden", (root,)) == "sensitive"
    assert _reason(root / "node_modules", (root,)) == "sensitive"


def test_rejects_missing_and_file(tmp_path: Path) -> None:
    root = tmp_path / "root"
    root.mkdir()
    assert _reason(root / "missing", (root,)) == "missing"
    file_path = root / "file.txt"
    file_path.write_text("x")
    assert _reason(file_path, (root,)) == "not_directory"


def test_rejects_when_no_roots(tmp_path: Path) -> None:
    project = tmp_path / "app"
    project.mkdir()
    assert _reason(project, ()) == "no_roots"


def test_redact_secrets_masks_tokens_and_keys() -> None:
    token = "123456789:AA" + "x" * 34
    text = (
        f"token {token} key sk-{'a' * 24} google AIza{'b' * 30} "
        "Authorization: Bearer supersecret password=hunter2"
    )
    cleaned = redact_secrets(text)
    assert token not in cleaned
    assert "sk-" not in cleaned
    assert "AIza" not in cleaned
    assert "supersecret" not in cleaned
    assert "hunter2" not in cleaned
    assert "<TELEGRAM_TOKEN>" in cleaned
    assert "<API_KEY>" in cleaned
    assert redact_secrets("") == ""
