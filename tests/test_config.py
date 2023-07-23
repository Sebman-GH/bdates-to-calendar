import pytest
import yaml

from src.config import ReminderConfig, _parse_reminder, load_config


def _write_yaml(path, **overrides):
    data = {
        "output_path": "./output/birthdays.ics",
        "contacts_path": "./output/contacts.txt",
        "session_path": "./data/session",
        "calendar_name": "Birthdays",
        "lang": "en",
        "reminders": [{"days_before": 7, "time_of_day": "09:00"}],
        **overrides,
    }
    path.write_text(yaml.dump(data), encoding="utf-8")
    return str(path)


def _write_env(path, **fields):
    content = "\n".join(f"{k}={v}" for k, v in fields.items())
    path.write_text(content, encoding="utf-8")
    return str(path)


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for key in ("API_ID", "API_HASH", "PHONE"):
        monkeypatch.delenv(key, raising=False)


def test_load_config_valid(tmp_path):
    env = _write_env(tmp_path / ".env", API_ID="12345", API_HASH="abc", PHONE="+79001234567")
    cfg = _write_yaml(tmp_path / "config.yaml")
    config = load_config(env, cfg)
    assert config.api_id == 12345
    assert config.api_hash == "abc"
    assert config.phone == "+79001234567"
    assert config.lang == "en"
    assert len(config.reminders) == 1


def test_load_config_missing_api_id(tmp_path):
    env = _write_env(tmp_path / ".env", API_HASH="abc", PHONE="+79001234567")
    cfg = _write_yaml(tmp_path / "config.yaml")
    with pytest.raises(ValueError, match="API_ID"):
        load_config(env, cfg)


def test_load_config_non_integer_api_id(tmp_path):
    env = _write_env(tmp_path / ".env", API_ID="notanint", API_HASH="abc", PHONE="+79001234567")
    cfg = _write_yaml(tmp_path / "config.yaml")
    with pytest.raises(ValueError, match="API_ID"):
        load_config(env, cfg)


def test_load_config_invalid_lang(tmp_path):
    env = _write_env(tmp_path / ".env", API_ID="12345", API_HASH="abc", PHONE="+79001234567")
    cfg = _write_yaml(tmp_path / "config.yaml", lang="de")
    with pytest.raises(ValueError, match="lang"):
        load_config(env, cfg)


def test_load_config_multiple_reminders(tmp_path):
    env = _write_env(tmp_path / ".env", API_ID="12345", API_HASH="abc", PHONE="+79001234567")
    cfg = _write_yaml(
        tmp_path / "config.yaml",
        reminders=[
            {"days_before": 7, "time_of_day": "09:00"},
            {"days_before": 1, "time_of_day": "08:00"},
        ],
    )
    config = load_config(env, cfg)
    assert len(config.reminders) == 2
    assert config.reminders[0].days_before == 7
    assert config.reminders[1].days_before == 1


def test_parse_reminder_valid():
    assert _parse_reminder({"days_before": 3, "time_of_day": "08:30"}, 0) == ReminderConfig(
        days_before=3, time_of_day="08:30"
    )


def test_parse_reminder_invalid_time():
    with pytest.raises(ValueError):
        _parse_reminder({"days_before": 1, "time_of_day": "25:00"}, 0)


def test_parse_reminder_invalid_time_format():
    with pytest.raises(ValueError):
        _parse_reminder({"days_before": 1, "time_of_day": "9am"}, 0)


def test_parse_reminder_negative_days():
    with pytest.raises(ValueError):
        _parse_reminder({"days_before": -1, "time_of_day": "09:00"}, 0)


def test_parse_reminder_missing_days():
    with pytest.raises(ValueError):
        _parse_reminder({"time_of_day": "09:00"}, 0)


def test_parse_reminder_not_a_dict():
    with pytest.raises(ValueError):
        _parse_reminder("09:00", 0)
