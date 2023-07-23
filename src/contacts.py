import asyncio
import logging
from dataclasses import dataclass

from telethon import TelegramClient
from telethon.errors import FloodWaitError
from telethon.tl.functions.contacts import GetContactsRequest
from telethon.tl.functions.users import GetFullUserRequest
from tqdm import tqdm

logger = logging.getLogger(__name__)

_REQUEST_DELAY = 0.05
_FLOOD_RETRY_LIMIT = 1


@dataclass(frozen=True)
class ContactBirthday:
    user_id: int
    display_name: str
    username: str | None
    day: int
    month: int
    year: int | None


async def fetch_contacts_with_birthdays(client: TelegramClient) -> list[ContactBirthday]:
    result = await client(GetContactsRequest(hash=0))
    users = result.users
    logger.debug("got %d contacts", len(users))

    contacts: list[ContactBirthday] = []

    for user in tqdm(users, desc="Fetching birthdays", unit="contact"):
        birthday = await _get_birthday(client, user)
        if birthday is None:
            logger.debug("no birthday: %s", _user_label(user))
            await asyncio.sleep(_REQUEST_DELAY)
            continue

        contacts.append(
            ContactBirthday(
                user_id=user.id,
                display_name=_build_display_name(user),
                username=user.username,
                day=birthday.day,
                month=birthday.month,
                year=getattr(birthday, "year", None),
            )
        )
        await asyncio.sleep(_REQUEST_DELAY)

    contacts.sort(key=lambda c: (c.month, c.day))
    return contacts


async def _get_birthday(client: TelegramClient, user: object) -> object | None:
    for attempt in range(_FLOOD_RETRY_LIMIT + 1):
        try:
            full = await client(GetFullUserRequest(user))
            return full.full_user.birthday
        except FloodWaitError as exc:
            if attempt >= _FLOOD_RETRY_LIMIT:
                logger.debug("flood limit hit for %s, skipping", _user_label(user))
                return None
            logger.debug("flood wait %ds for %s", exc.seconds, _user_label(user))
            await asyncio.sleep(exc.seconds)
    return None


def _build_display_name(user: object) -> str:
    first = getattr(user, "first_name", None) or ""
    last = getattr(user, "last_name", None) or ""
    name = f"{first} {last}".strip()
    if name:
        return name
    username = getattr(user, "username", None)
    if username:
        return username
    return str(getattr(user, "id", "unknown"))


def _user_label(user: object) -> str:
    username = getattr(user, "username", None)
    if username:
        return f"@{username}"
    return f"id={getattr(user, 'id', '?')}"
