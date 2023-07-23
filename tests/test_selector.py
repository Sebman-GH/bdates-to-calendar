import pytest

from src.selector import _format_birthday, parse_selection, write_contacts_table


def test_parse_selection_single():
    assert parse_selection("3", 10) == [3]


def test_parse_selection_multiple():
    assert parse_selection("1, 4, 7", 10) == [1, 4, 7]


def test_parse_selection_sorted():
    assert parse_selection("7, 2, 5", 10) == [2, 5, 7]


def test_parse_selection_deduplication():
    assert parse_selection("3, 3, 5", 10) == [3, 5]


def test_parse_selection_out_of_range():
    with pytest.raises(ValueError):
        parse_selection("11", 10)


def test_parse_selection_zero():
    with pytest.raises(ValueError):
        parse_selection("0", 10)


def test_parse_selection_non_integer():
    with pytest.raises(ValueError):
        parse_selection("abc", 10)


def test_parse_selection_empty():
    with pytest.raises(ValueError):
        parse_selection("", 10)


def test_format_birthday_without_year():
    assert _format_birthday(15, 8, None) == "15 Aug"


def test_format_birthday_with_year():
    assert _format_birthday(22, 1, 1990) == "22 Jan 1990"


def test_format_birthday_leading_zero():
    assert _format_birthday(3, 5, None) == "03 May"


def test_write_contacts_table_creates_file(tmp_path, contacts):
    path = str(tmp_path / "contacts.txt")
    write_contacts_table(contacts, path)
    assert (tmp_path / "contacts.txt").exists()


def test_write_contacts_table_content(tmp_path, contacts):
    path = str(tmp_path / "contacts.txt")
    write_contacts_table(contacts, path)
    content = (tmp_path / "contacts.txt").read_text(encoding="utf-8")
    assert "Anna" in content
    assert "15 Aug" in content
    assert "Andrei K." in content


def test_write_contacts_table_creates_parent_dirs(tmp_path, contacts):
    path = str(tmp_path / "nested" / "dir" / "contacts.txt")
    write_contacts_table(contacts, path)
    assert (tmp_path / "nested" / "dir" / "contacts.txt").exists()
