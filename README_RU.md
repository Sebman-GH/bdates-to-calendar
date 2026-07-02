# bdates-to-calendar

Экспорт дней рождения из контактов Telegram в файл `.ics` для Google Calendar.

Подключается к аккаунту через MTProto, читает день рождения из профиля каждого контакта, затем предлагает выбрать, кого включить в файл. Контакты без дня рождения или со скрытым профилем пропускаются.

## Требования

- Python 3.11+
- API-ключи Telegram с [my.telegram.org](https://my.telegram.org) (раздел API development tools)

## Настройка

Скопируй `.env.example` в `.env` и заполни:

```
API_ID=твой_api_id
API_HASH=твой_api_hash
PHONE=+79001234567
```

Отредактируй `config.yaml`:

```yaml
output_path: "./output/birthdays.ics"
contacts_path: "./output/contacts.txt"
session_path: "./data/session"
calendar_name: "Дни рождения"
lang: "ru"  # "en" или "ru"
reminders:
  - days_before: 7
    time_of_day: "09:00"
  - days_before: 1
    time_of_day: "09:00"
```

`lang` задаёт язык названий событий в экспортируемом файле. Файл сессии по пути `session_path` сохраняет авторизацию между запусками.

## Запуск

```bash
pip install -r requirements.txt
python main.py
```

При первом запуске Telegram отправит код на телефон. После этого сессия сохраняется и повторная авторизация не нужна.

## Docker

```bash
docker compose run --rm bdates
```
## Импорт в Google Calendar

Открой Google Calendar, перейди в Настройки, затем Импорт и экспорт, и импортируй `.ics` файл.

## Пример

```
#  | Display Name  | Username  | Birthday
---+---------------+-----------+---------
1  | Иван Иванов   | @ivan     | 03 Jan
2  | Мария Петрова | -         | 15 Jun 1990
```

Введи `1, 2` или `all`.
