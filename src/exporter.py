import os
from datetime import date, datetime, timedelta, timezone

from icalendar import Alarm, Calendar, Event, vText

from src.config import ReminderConfig
from src.contacts import ContactBirthday

_LEAP_YEAR = 2000

_SUMMARY_TEMPLATES: dict[str, str] = {
    "en": "{display_name}'s Birthday",
    "ru": "День рождения: {display_name}",
}


def build_calendar(
    contacts: list[ContactBirthday],
    calendar_name: str,
    lang: str,
    reminders: tuple[ReminderConfig, ...],
) -> Calendar:
    cal = Calendar()
    cal.add("PRODID", "-//bdates-to-calendar//EN")
    cal.add("VERSION", "2.0")
    cal.add("X-WR-CALNAME", calendar_name)
    cal.add("X-WR-CALDESC", calendar_name)
    cal.add("CALSCALE", "GREGORIAN")

    for contact in contacts:
        cal.add_component(build_event(contact, lang, reminders))

    return cal


def build_event(
    contact: ContactBirthday,
    lang: str,
    reminders: tuple[ReminderConfig, ...],
) -> Event:
    event = Event()
    year = contact.year if contact.year else _LEAP_YEAR
    event.add("DTSTART", date(year, contact.month, contact.day))
    event.add("RRULE", {"FREQ": "YEARLY"})
    event.add(
        "SUMMARY",
        vText(_SUMMARY_TEMPLATES[lang].format(display_name=contact.display_name)),
    )
    event.add("UID", f"birthday-{contact.user_id}@bdates-to-calendar")
    event.add("DTSTAMP", datetime.now(tz=timezone.utc))
    event.add("TRANSP", "TRANSPARENT")

    for reminder in reminders:
        event.add_component(build_alarm(reminder))

    return event


def build_alarm(reminder: ReminderConfig) -> Alarm:
    h, m = _parse_time(reminder.time_of_day)
    trigger = timedelta(days=-reminder.days_before, hours=h, minutes=m)

    alarm = Alarm()
    alarm.add("ACTION", "DISPLAY")
    alarm.add("DESCRIPTION", "Birthday reminder")
    alarm.add("TRIGGER", trigger)
    return alarm


def write_ics(calendar: Calendar, output_path: str) -> None:
    parent = os.path.dirname(output_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(output_path, "wb") as f:
        f.write(calendar.to_ical())


def _parse_time(time_of_day: str) -> tuple[int, int]:
    parts = time_of_day.split(":")
    return int(parts[0]), int(parts[1])
