import pytest

from src.contacts import ContactBirthday


@pytest.fixture
def contacts():
    return [
        ContactBirthday(user_id=1,  display_name="Anna",      username="anna",   day=15, month=8,  year=None),
        ContactBirthday(user_id=2,  display_name="Ivan",       username=None,     day=22, month=1,  year=None),
        ContactBirthday(user_id=3,  display_name="Dmitry",     username="dmitry", day=11, month=8,  year=None),
    ]
