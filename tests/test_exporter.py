from datetime import date, timedelta

import pytest

from src.config import ReminderConfig
from src.contacts import ContactBirthday
from src.exporter import build_alarm, build_calendar, build_event, write_ics


def test_build_event_rrule(contacts):
    event = build_event(contacts[0], "en", ())
    assert b"RRULE:FREQ=YEARLY" in event.to_ical()


def test_build_event_dtstart_no_year(contacts):
    # Anna, 15 Aug, year=None -> fallback to 2000 (leap year)
    event = build_event(contacts[0], "en", ())
    assert event["DTSTART"].dt == date(2000, 8, 15)


def test_build_event_dtstart_with_year():
    contact = ContactBirthday(user_id=99, display_name="Тест", username=None, day=5, month=3, year=1990)
    event = build_event(contact, "en", ())
    assert event["DTSTART"].dt == date(1990, 3, 5)


def test_build_event_summary_en(contacts):
    event = build_event(contacts[0], "en", ())
    assert str(event["SUMMARY"]) == "Anna's Birthday"


def test_build_event_summary_ru(contacts):
    event = build_event(contacts[0], "ru", ())
    assert str(event["SUMMARY"]) == "День рождения: Anna"


def test_build_event_uid(contacts):
    event = build_event(contacts[0], "en", ())
    assert str(event["UID"]) == "birthday-1@bdates-to-calendar"


def test_build_event_uid_unique(contacts):
    uids = [str(build_event(c, "en", ())["UID"]) for c in contacts]
    assert len(uids) == len(set(uids))


def test_build_event_transparent(contacts):
    event = build_event(contacts[0], "en", ())
    assert str(event["TRANSP"]) == "TRANSPARENT"


def test_build_event_alarm_count(contacts):
    reminders = (
        ReminderConfig(days_before=7, time_of_day="09:00"),
        ReminderConfig(days_before=1, time_of_day="09:00"),
    )
    event = build_event(contacts[0], "en", reminders)
    alarms = [c for c in event.walk() if c.name == "VALARM"]
    assert len(alarms) == 2


def test_build_alarm_trigger():
    alarm = build_alarm(ReminderConfig(days_before=7, time_of_day="09:00"))
    assert alarm["TRIGGER"].dt == timedelta(days=-7, hours=9)


def test_build_alarm_trigger_same_day():
    alarm = build_alarm(ReminderConfig(days_before=0, time_of_day="08:30"))
    assert alarm["TRIGGER"].dt == timedelta(hours=8, minutes=30)


def test_build_alarm_action():
    alarm = build_alarm(ReminderConfig(days_before=1, time_of_day="09:00"))
    assert str(alarm["ACTION"]) == "DISPLAY"


def test_build_calendar_event_count(contacts):
    cal = build_calendar(contacts, "Birthdays", "en", ())
    events = [c for c in cal.walk() if c.name == "VEVENT"]
    assert len(events) == len(contacts)


def test_build_calendar_name(contacts):
    cal = build_calendar(contacts, "My Birthdays", "en", ())
    assert str(cal["X-WR-CALNAME"]) == "My Birthdays"


def test_write_ics_creates_file(tmp_path, contacts):
    path = str(tmp_path / "birthdays.ics")
    write_ics(build_calendar(contacts, "Birthdays", "en", ()), path)
    assert (tmp_path / "birthdays.ics").exists()


def test_write_ics_valid_content(tmp_path, contacts):
    path = str(tmp_path / "birthdays.ics")
    write_ics(build_calendar(contacts, "Birthdays", "en", ()), path)
    content = (tmp_path / "birthdays.ics").read_bytes()
    assert b"BEGIN:VCALENDAR" in content
    assert b"BEGIN:VEVENT" in content
    assert b"RRULE:FREQ=YEARLY" in content


def test_write_ics_creates_parent_dirs(tmp_path, contacts):
    path = str(tmp_path / "nested" / "birthdays.ics")
    write_ics(build_calendar(contacts, "Birthdays", "en", ()), path)
    assert (tmp_path / "nested" / "birthdays.ics").exists()
