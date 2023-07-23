from contextlib import asynccontextmanager
from typing import AsyncGenerator

from telethon import TelegramClient

from src.config import AppConfig


@asynccontextmanager
async def telegram_session(config: AppConfig) -> AsyncGenerator[TelegramClient, None]:
    client = TelegramClient(config.session_path, config.api_id, config.api_hash)
    await client.start(phone=lambda: config.phone)
    try:
        yield client
    finally:
        await client.disconnect()
