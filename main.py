import asyncio
import logging
import sys

from src.auth import telegram_session
from src.config import load_config
from src.contacts import fetch_contacts_with_birthdays
from src.exporter import build_calendar, write_ics
from src.selector import prompt_selection

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


async def run() -> None:
    try:
        config = load_config()
    except (ValueError, FileNotFoundError) as exc:
        logger.error("Configuration error: %s", exc)
        sys.exit(1)

    async with telegram_session(config) as client:
        logger.info("fetching contacts...")
        contacts = await fetch_contacts_with_birthdays(client)

        if not contacts:
            logger.info("no contacts with birthdays found")
            return

        logger.info("found %d contacts with birthdays", len(contacts))
        selected = prompt_selection(contacts, config.contacts_path)
        if not selected:
            logger.info("nothing selected")
            return

        calendar = build_calendar(selected, config.calendar_name, config.lang, config.reminders)
        write_ics(calendar, config.output_path)
        logger.info("exported %d events to %s", len(selected), config.output_path)


if __name__ == "__main__":
    asyncio.run(run())
