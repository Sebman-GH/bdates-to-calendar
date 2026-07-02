# bdates-to-calendar

Export birthdays from Telegram contacts to an `.ics` file for Google Calendar.

Connects to your account via MTProto, fetches each contact's birthday from their profile, then lets you pick which ones to include. Contacts with hidden or unset birthdays are skipped.

## Requirements

- Python 3.11+
- Telegram API credentials from [my.telegram.org](https://my.telegram.org) (API development tools)

## Setup

Copy `.env.example` to `.env` and fill in your credentials:

```
API_ID=your_api_id
API_HASH=your_api_hash
PHONE=+15555550100
```

Edit `config.yaml` as needed:

```yaml
output_path: "./output/birthdays.ics"
contacts_path: "./output/contacts.txt"
session_path: "./data/session"
calendar_name: "Birthdays"
lang: "en"  # "en" or "ru"
reminders:
  - days_before: 7
    time_of_day: "09:00"
  - days_before: 1
    time_of_day: "09:00"
```

`lang` controls the event title language in the exported file. The session file at `session_path` persists authentication between runs.

## Running

```bash
pip install -r requirements.txt
python main.py
```

The first run sends a code to your phone — enter it when prompted. Subsequent runs skip auth.

## Docker

```bash
docker compose run --rm bdates
```

## Importing into Google Calendar

Open Google Calendar, go to Settings, then Import & export, and import the `.ics` file.

## Example

```
#  | Display Name  | Username  | Birthday
---+---------------+-----------+---------
1  | Jane Doe      | @janedoe  | 03 Jan
2  | John Smith    | -         | 15 Jun 1985
```

Enter `1, 2` or `all`.
