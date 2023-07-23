import os
from dataclasses import dataclass

import yaml
from dotenv import load_dotenv

_SUPPORTED_LANGS = {"en", "ru"}


@dataclass(frozen=True)
class ReminderConfig:
    days_before: int
    time_of_day: str


@dataclass(frozen=True)
class AppConfig:
    api_id: int
    api_hash: str
    phone: str
    session_path: str
    output_path: str
    contacts_path: str
    calendar_name: str
    lang: str
    reminders: tuple[ReminderConfig, ...]


def load_config(env_path: str = ".env", yaml_path: str = "config.yaml") -> AppConfig:
    load_dotenv(env_path)

    raw_api_id = os.environ.get("API_ID", "")
    api_hash = os.environ.get("API_HASH", "")
    phone = os.environ.get("PHONE", "")

    if not raw_api_id:
        raise ValueError("API_ID is not set in the environment or .env file")
    if not api_hash:
        raise ValueError("API_HASH is not set in the environment or .env file")
    if not phone:
        raise ValueError("PHONE is not set in the environment or .env file")

    try:
        api_id = int(raw_api_id)
    except ValueError:
        raise ValueError(f"API_ID must be an integer, got: {raw_api_id!r}")

    with open(yaml_path, encoding="utf-8") as f:
        data = yaml.safe_load(f)

    output_path = data.get("output_path")
    contacts_path = data.get("contacts_path")
    session_path = data.get("session_path")
    calendar_name = data.get("calendar_name")
    lang = data.get("lang", "en")

    if not output_path:
        raise ValueError("output_path is not set in config.yaml")
    if not contacts_path:
        raise ValueError("contacts_path is not set in config.yaml")
    if not session_path:
        raise ValueError("session_path is not set in config.yaml")
    if not calendar_name:
        raise ValueError("calendar_name is not set in config.yaml")
    if lang not in _SUPPORTED_LANGS:
        raise ValueError(f"lang must be one of {_SUPPORTED_LANGS}, got: {lang!r}")

    raw_reminders = data.get("reminders", [])
    reminders = tuple(
        _parse_reminder(r, i) for i, r in enumerate(raw_reminders)
    )

    return AppConfig(
        api_id=api_id,
        api_hash=api_hash,
        phone=phone,
        session_path=session_path,
        output_path=output_path,
        contacts_path=contacts_path,
        calendar_name=calendar_name,
        lang=lang,
        reminders=reminders,
    )


def _parse_reminder(raw: object, index: int) -> ReminderConfig:
    if not isinstance(raw, dict):
        raise ValueError(f"reminders[{index}] must be a mapping, got: {type(raw).__name__}")

    days_before = raw.get("days_before")
    time_of_day = raw.get("time_of_day")

    if days_before is None:
        raise ValueError(f"reminders[{index}].days_before is required")
    if not isinstance(days_before, int) or days_before < 0:
        raise ValueError(f"reminders[{index}].days_before must be a non-negative integer")
    if not time_of_day:
        raise ValueError(f"reminders[{index}].time_of_day is required")

    try:
        parts = str(time_of_day).split(":")
        h, m = int(parts[0]), int(parts[1])
        if not (0 <= h <= 23 and 0 <= m <= 59):
            raise ValueError
    except (IndexError, ValueError):
        raise ValueError(
            f"reminders[{index}].time_of_day must be HH:MM format, got: {time_of_day!r}"
        )

    return ReminderConfig(days_before=days_before, time_of_day=str(time_of_day))
