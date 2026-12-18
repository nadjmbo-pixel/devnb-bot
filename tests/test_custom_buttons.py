"""End-to-end tests for the custom button wizard."""

from __future__ import annotations

from types import SimpleNamespace

from bot.handlers.custom_buttons import (
    custom_button_callback,
    handle_button_input,
)
from bot.services.i18n import t


class FakeMessage:
    def __init__(self, text="", photo=None, document=None):
        self.text = text
        self.photo = photo
        self.document = document
        self.replies = []

    async def reply_text(self, text, **kwargs):
        self.replies.append((text, kwargs))


class FakeQuery:
    def __init__(self, data):
        self.data = data
        self.answers = []
        self.edits = []
        self.message = SimpleNamespace(chat_id=999)

    async def answer(self, text=None, show_alert=False):
        self.answers.append((text, show_alert))

    async def edit_message_text(self, text, **kwargs):
        self.edits.append((text, kwargs))


def make_update(user_id, message=None, query=None):
    return SimpleNamespace(
        effective_user=SimpleNamespace(id=user_id),
        effective_message=message,
        callback_query=query,
    )


def make_context():
    from bot.database import CustomButtonRepository, Database
    import tempfile

    db = Database(tempfile.mktemp(suffix=".db"), tempfile.mkdtemp())
    state = {"db": db}
    repo = CustomButtonRepository(db)

    async def init():
        await db.initialize()

    import asyncio
    asyncio.get_event_loop().run_until_complete(init())

    return SimpleNamespace(
        user_data={"lang": "ar"},
        bot_data={
            "config": SimpleNamespace(is_admin=lambda uid: uid == 111),
            "custom_buttons": repo,
        },
        bot=SimpleNamespace(send_photo=None, send_document=None),
    )


async def test_full_button_build_flow(db) -> None:
    from bot.database import CustomButtonRepository

    repo = CustomButtonRepository(db)
    context = SimpleNamespace(
        user_data={"lang": "ar"},
        bot_data={
            "config": SimpleNamespace(is_admin=lambda uid: uid == 111),
            "custom_buttons": repo,
        },
        bot=SimpleNamespace(),
    )

    # 1. Add button label
    msg = FakeMessage(text="أفلام")
    assert await handle_button_input(make_update(111, msg), context) is False  # no step yet

    # Simulate pressing "add" callback to set the step
    q = FakeQuery("btn:add")
    await custom_button_callback(make_update(111, query=q), context)
    assert context.user_data["cb_wizard"]["step"] == "label"

    # 2. Label
    msg = FakeMessage(text="أفلام")
    assert await handle_button_input(make_update(111, msg), context) is True
    assert context.user_data["cb_wizard"]["buttons"][0]["label"] == "أفلام"
    assert context.user_data["cb_wizard"]["step"] == "text"

    # 3. Text
    msg = FakeMessage(text="قائمة الأفلام")
    assert await handle_button_input(make_update(111, msg), context) is True
    assert context.user_data["cb_wizard"]["buttons"][0]["text"] == "قائمة الأفلام"
    assert context.user_data["cb_wizard"]["step"] == "file"

    # 4. Skip file with text
    msg = FakeMessage(text="تخطي")
    assert await handle_button_input(make_update(111, msg), context) is True
    assert context.user_data["cb_wizard"]["step"] is None
    assert context.user_data["cb_wizard"]["buttons"][0]["file_id"] is None

    # 5. Confirm publish
    q = FakeQuery("btn:confirm")
    await custom_button_callback(make_update(111, query=q), context)
    buttons = await repo.all()
    assert len(buttons) == 1
    assert buttons[0]["label"] == "أفلام"
    assert buttons[0]["text"] == "قائمة الأفلام"
    assert context.user_data["cb_wizard"]["buttons"] == []


async def test_button_with_photo_file(db) -> None:
    from bot.database import CustomButtonRepository

    repo = CustomButtonRepository(db)
    context = SimpleNamespace(
        user_data={"lang": "ar"},
        bot_data={
            "config": SimpleNamespace(is_admin=lambda uid: uid == 111),
            "custom_buttons": repo,
        },
        bot=SimpleNamespace(),
    )

    # add button
    await custom_button_callback(make_update(111, query=FakeQuery("btn:add")), context)
    await handle_button_input(make_update(111, FakeMessage(text="صورة")), context)
    await handle_button_input(make_update(111, FakeMessage(text="نص مع صورة")), context)

    # 4. Send a photo during the file step — must be stored, not echoed
    photo = SimpleNamespace(file_id="photo-file-id")
    msg = FakeMessage(photo=[photo])
    assert await handle_button_input(make_update(111, msg), context) is True
    assert context.user_data["cb_wizard"]["buttons"][0]["file_id"] == "photo-file-id"
    assert context.user_data["cb_wizard"]["buttons"][0]["file_type"] == "photo"

    # confirm
    await custom_button_callback(make_update(111, query=FakeQuery("btn:confirm")), context)
    buttons = await repo.all()
    assert buttons[0]["file_id"] == "photo-file-id"
    assert buttons[0]["file_type"] == "photo"


async def test_button_with_option(db) -> None:
    from bot.database import CustomButtonRepository

    repo = CustomButtonRepository(db)
    context = SimpleNamespace(
        user_data={"lang": "ar"},
        bot_data={
            "config": SimpleNamespace(is_admin=lambda uid: uid == 111),
            "custom_buttons": repo,
        },
        bot=SimpleNamespace(),
    )

    # add a button first
    await custom_button_callback(make_update(111, query=FakeQuery("btn:add")), context)
    await handle_button_input(make_update(111, FakeMessage(text="قسم")), context)
    await handle_button_input(make_update(111, FakeMessage(text="نص القسم")), context)
    await handle_button_input(make_update(111, FakeMessage(text="تخطي")), context)

    # add option to button 0
    await custom_button_callback(make_update(111, query=FakeQuery("btn:optpick")), context)
    await custom_button_callback(make_update(111, query=FakeQuery("btn:optadd:0")), context)
    assert context.user_data["cb_wizard"]["step"] == "opt_label"

    await handle_button_input(make_update(111, FakeMessage(text="خيار 1")), context)
    await handle_button_input(make_update(111, FakeMessage(text="نص الخيار")), context)
    await handle_button_input(make_update(111, FakeMessage(text="تخطي")), context)

    opts = context.user_data["cb_wizard"]["buttons"][0]["options"]
    assert len(opts) == 1
    assert opts[0]["label"] == "خيار 1"
    assert opts[0]["text"] == "نص الخيار"

    # confirm
    await custom_button_callback(make_update(111, query=FakeQuery("btn:confirm")), context)
    buttons = await repo.all()
    options = await repo.options_for_button(int(buttons[0]["id"]))
    assert len(options) == 1
    assert options[0]["label"] == "خيار 1"
