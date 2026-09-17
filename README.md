# pidorbot

A Telegram bot that randomly picks one participant of a chat every day. Written in Python (python-telegram-bot + aiosqlite).

## Commands

| Command | Description |
|---|---|
| `/start` | Greeting and language selection |
| `/pidorjoin` | Join the participant list |
| `/pidorleave` | Leave the list |
| `/pidor` | Find out who today's pick is (once per day) |
| `/pidortop` | All-time leaderboard |
| `/lang en/ru` | Switch language |

Supported languages: Russian and English.

Bonus broadcasts: Furry Tuesday and Femboy Friday are sent to chats with participants.

## Requirements

- Python 3.10+
- pip

## Installation

```bash
git clone <repo-url>
cd pidorbot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuration

Create a `.env` file (or export the environment variables) based on `.env.example`:

```bash
cp .env.example .env
```

| Variable | Required | Description |
|---|---|---|
| `BOT_TOKEN` | yes | Bot token from [@BotFather](https://t.me/BotFather) |
| `BOT_API_URL` | no | Base URL of a local Bot API server (for example `http://127.0.0.1:8082`) |
| `DB_PATH` | no | Path to the SQLite file (default `pidorbot.db`) |

## Running

```bash
python3 main.py
```

## Structure

```
main.py              entry point: polling, scheduler, command setup
src/
  db.py              SQLite handling (participants, cache, history, settings)
  handlers.py        message and callback query handling
  i18n.py            localization strings (ru/en)
```

## License

MIT
