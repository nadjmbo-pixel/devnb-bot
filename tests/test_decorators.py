from __future__ import annotations

from types import SimpleNamespace

from bot.utils.decorators import admin_only


class FakeMessage:
    def __init__(self) -> None:
        self.replies: list[str] = []

    async def reply_text(self, text: str, **_kwargs) -> None:
        self.replies.append(text)


class FakeQuery:
    def __init__(self) -> None:
        self.answers: list[tuple[str | None, bool]] = []

    async def answer(self, text: str | None = None, show_alert: bool = False) -> None:
        self.answers.append((text, show_alert))


class FakeEvents:
    def __init__(self) -> None:
        self.logs: list[tuple[str, str, str]] = []

    async def log(self, level: str, category: str, message: str, user_id=None) -> None:
        self.logs.append((level, category, message))


def make_context(settings) -> SimpleNamespace:
    return SimpleNamespace(
        bot_data={"config": settings, "events": FakeEvents()},
        user_data={"lang": "ar"},
    )


def make_update(user_id: int, callback: bool = False) -> SimpleNamespace:
    return SimpleNamespace(
        effective_user=SimpleNamespace(id=user_id),
        effective_message=FakeMessage(),
        callback_query=FakeQuery() if callback else None,
    )


async def test_non_admin_is_blocked(settings) -> None:
    called = False

    @admin_only
    async def handler(update, context):
        nonlocal called
        called = True

    update = make_update(999)
    context = make_context(settings)
    await handler(update, context)

    assert called is False
    assert update.effective_message.replies
    assert "مدير" in update.effective_message.replies[0]
    assert context.bot_data["events"].logs
    assert context.bot_data["events"].logs[0][1] == "security"


async def test_non_admin_callback_gets_alert(settings) -> None:
    called = False

    @admin_only
    async def handler(update, context):
        nonlocal called
        called = True

    update = make_update(999, callback=True)
    context = make_context(settings)
    await handler(update, context)

    assert called is False
    assert update.callback_query.answers
    assert update.callback_query.answers[0][1] is True


async def test_admin_is_allowed(settings) -> None:
    called = False

    @admin_only
    async def handler(update, context):
        nonlocal called
        called = True
        return "ok"

    update = make_update(111)
    context = make_context(settings)
    result = await handler(update, context)

    assert called is True
    assert result == "ok"
    assert not context.bot_data["events"].logs
