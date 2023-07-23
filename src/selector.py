import calendar
import os

from src.contacts import ContactBirthday

_MONTH_ABBR = {i: calendar.month_abbr[i] for i in range(1, 13)}


def write_contacts_table(contacts: list[ContactBirthday], path: str) -> None:
    rows = [_format_row(i + 1, c) for i, c in enumerate(contacts)]
    headers = ("#", "Display Name", "Username", "Birthday")

    widths = tuple(
        max(len(headers[i]), max((len(r[i]) for r in rows), default=0))
        for i in range(4)
    )

    separator = "-+-".join("-" * w for w in widths)
    header_line = " | ".join(h.ljust(widths[i]) for i, h in enumerate(headers))

    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)

    with open(path, "w", encoding="utf-8") as f:
        f.write(header_line + "\n")
        f.write(separator + "\n")
        for row in rows:
            f.write(" | ".join(cell.ljust(widths[i]) for i, cell in enumerate(row)) + "\n")


def prompt_selection(contacts: list[ContactBirthday], contacts_path: str) -> list[ContactBirthday]:
    write_contacts_table(contacts, contacts_path)
    print(f"Contact list saved to {contacts_path}\n")

    while True:
        raw = input('Select (#,#,...) or "all": ').strip()
        if not raw:
            continue
        if raw.lower() == "all":
            return list(contacts)
        try:
            indices = parse_selection(raw, len(contacts))
            return [contacts[i - 1] for i in indices]
        except ValueError as exc:
            print(exc)


def parse_selection(raw: str, max_index: int) -> list[int]:
    parts = [p.strip() for p in raw.split(",")]
    indices: list[int] = []

    for part in parts:
        if not part:
            continue
        try:
            value = int(part)
        except ValueError:
            raise ValueError(f"{part!r} is not a valid number")
        if not (1 <= value <= max_index):
            raise ValueError(f"{value} out of range (1–{max_index})")
        if value not in indices:
            indices.append(value)

    if not indices:
        raise ValueError("empty selection")

    return sorted(indices)


def _format_row(index: int, contact: ContactBirthday) -> tuple[str, str, str, str]:
    username = f"@{contact.username}" if contact.username else "-"
    birthday = _format_birthday(contact.day, contact.month, contact.year)
    return (str(index), contact.display_name, username, birthday)


def _format_birthday(day: int, month: int, year: int | None) -> str:
    month_abbr = _MONTH_ABBR[month]
    if year is None:
        return f"{day:02d} {month_abbr}"
    return f"{day:02d} {month_abbr} {year}"
