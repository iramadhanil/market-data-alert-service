"""Who may talk to the bot, and what it needs to start. Nothing is sent."""

import asyncio
import time
from datetime import datetime

import pytest
from telegram import Chat, Message, MessageEntity, Update

from config import TelegramConfig, config
from telegram_bot import IHSGAlertBot


@pytest.fixture
def bot(monkeypatch):
    monkeypatch.setattr(config.telegram, "bot_token", "1:test")
    monkeypatch.setattr(config.telegram, "chat_id", "42")
    return IHSGAlertBot(screener=None)


def command(chat_id):
    entity = MessageEntity(type="bot_command", offset=0, length=5)
    chat = Chat(id=chat_id, type="private")
    return Update(1, message=Message(1, datetime(2026, 4, 1), chat, text="/scan", entities=[entity]))


@pytest.mark.parametrize("chat_id, answered", [(42, True), (43, False)])
def test_only_the_configured_chat_is_answered(bot, chat_id, answered):
    update = command(chat_id)
    update.message.set_bot(type("Bot", (), {"username": "test"})())
    handlers = bot.app.handlers[0]
    assert any(h.check_update(update) for h in handlers) is answered


def test_a_scan_does_not_block_the_bot(bot):
    class SlowScreener:
        def scan_all(self, tickers):
            time.sleep(0.3)
            return []

    async def ticks_during_scan():
        bot.screener = SlowScreener()
        scan, ticks = asyncio.create_task(bot._scan()), 0
        while not scan.done():
            await asyncio.sleep(0.01)
            ticks += 1
        return ticks

    assert asyncio.run(ticks_during_scan()) > 5


@pytest.mark.parametrize(
    "token, chat, missing",
    [("1:a", "-100123", []), ("", "42", ["TELEGRAM_BOT_TOKEN"]), ("1:a", "", ["TELEGRAM_CHAT_ID"])],
)
def test_missing_settings_are_named(token, chat, missing):
    assert TelegramConfig(token, chat).missing() == missing
