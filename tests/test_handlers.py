from __future__ import annotations

from types import SimpleNamespace

from bot.handlers.media import photo_handler
from bot.handlers.start import start_command
from bot.handlers.text import text_message


class FakeMessage:
    def __init__(self, text: str | None = None) -> None:
        self.text = text
        self.replies: list[tuple[str, dict]] = []
        self.photo = [SimpleNamespace(file_id="photo-file-id", file_size=2048)]

    async def reply_text(self, text: str, **kwargs) -> None:
        self.replies.append((text, kwargs))


class FakeEvents:
    def __init__(self) -> None:
        self.items: list[tuple] = []

    async def log(self, *args, **kwargs) -> None:
        self.items.append(args)


class FakeUsers:
    async def count_broadcast_recipients(self) -> int:
        return 3


class FakeFeatures:
    def __init__(self, enabled: bool = True) -> None:
        self.enabled = enabled

    async def is_enabled(self, key: str, default: bool = True) -> bool:
        return self.enabled


class FakeCustomButtons:
    def __init__(self, rows=None) -> None:
        self.rows = rows or []

    async def all(self):
        return self.rows


def make_update(user_id: int, message: FakeMessage):
    user = SimpleNamespace(id=user_id, is_bot=False, first_name="Tester", username="tester")
    return SimpleNamespace(effective_user=user, effective_message=message, callback_query=None)


def make_context(settings, *, features=None, user_data=None, custom_buttons=None):
    return SimpleNamespace(
        bot_data={
            "config": settings,
            "features": features or FakeFeatures(),
            "events": FakeEvents(),
            "users": FakeUsers(),
            "custom_buttons": custom_buttons or FakeCustomButtons(),
        },
        user_data=user_data if user_data is not None else {"lang": "ar"},
        bot=None,
    )


async def test_start_command_sends_empty_menu(settings) -> None:
    message = FakeMessage()
    update = make_update(111, message)
    await start_command(update, make_context(settings))

    assert message.replies
    text, kwargs = message.replies[0]
    assert "أهلاً" in text
    keyboard = kwargs["reply_markup"].inline_keyboard
    callbacks = [button.callback_data for row in keyboard for button in row]
    # Only the library button is shown by default; admin adds all other buttons.
    assert "lib:home" in callbacks


async def test_start_command_shows_custom_buttons(settings) -> None:
    buttons = [{"id": 7, "label": "أفلام"}]
    message = FakeMessage()
    update = make_update(555, message)
    await start_command(
        update, make_context(settings, custom_buttons=FakeCustomButtons(buttons))
    )
    keyboard = message.replies[0][1]["reply_markup"].inline_keyboard
    callbacks = [button.callback_data for row in keyboard for button in row]
    assert "btn:view:7" in callbacks
    assert "admin:home" not in callbacks


async def test_text_message_is_silent(settings) -> None:
    message = FakeMessage("مرحبا بالعالم")
    update = make_update(555, message)
    await text_message(update, make_context(settings))

    # Normal messages produce no reply at all.
    assert message.replies == []


async def test_photo_handler_is_silent(settings) -> None:
    message = FakeMessage()
    update = make_update(555, message)
    await photo_handler(update, make_context(settings))

    # Photos produce no echo; nothing is shown until /start.
    assert message.replies == []


async def test_admin_broadcast_text_creates_preview(settings) -> None:
    message = FakeMessage("إشعار تجريبي")
    update = make_update(111, message)
    context = make_context(settings, user_data={"lang": "ar", "awaiting_broadcast": True})
    await text_message(update, context)

    assert context.user_data["broadcast_text"] == "إشعار تجريبي"
    assert "broadcast_text" in context.user_data
    text, kwargs = message.replies[0]
    assert "معاينة" in text
    callbacks = [
        button.callback_data
        for row in kwargs["reply_markup"].inline_keyboard
        for button in row
    ]
    assert "admin:broadcast:send" in callbacks
