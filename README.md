# TG-Notify (Python)

A lightweight, zero-dependency (except `requests`) Python library to send notifications and log messages to Telegram.

## Features

- **Simple API** - Send messages with a single line of code
- **Formatted Output** - Support for Markdown/HTML and app name prefixes
- **Convenience Methods** - `info()`, `warning()`, `error()`, `success()` with emoji prefixes
- **Environment Support** - Auto-configure from `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`

## Installation

```bash
pip install tg-notify-py
```

## Quick Start

### 1. Get Credentials
1. **Bot Token**: Message [@BotFather](https://t.me/botfather) to create a bot.
2. **Chat ID**: Message your bot, then check `https://api.telegram.org/bot<TOKEN>/getUpdates` to find your `chat.id`.

### 2. Usage

```python
from tg_notify import TGNotify

# Initialize
notifier = TGNotify(
    bot_token="YOUR_BOT_TOKEN",
    chat_id="YOUR_CHAT_ID"
)

# Send a message
notifier.send("Deployment started... 🚀")

# Send with App Name (appears bold)
notifier.send("Backup completed", app_name="DatabaseService")

# Log levels
notifier.info("System is healthy")          # ℹ️ System is healthy
notifier.warning("Disk space low")          # ⚠️ Disk space low
notifier.error("Connection failed")         # 🔴 Connection failed
notifier.success("Build passed")            # ✅ Build passed
```

### 3. Using Environment Variables

Set your credentials:
```bash
export TELEGRAM_BOT_TOKEN="your_token"
export TELEGRAM_CHAT_ID="your_chat_id"
```

Then in Python:
```python
from tg_notify import TGNotify

# Automatically reads from env vars
notifier = TGNotify.from_env()
notifier.send("I'm alive!")
```

## API Reference

### `TGNotify(bot_token, chat_id, timeout=10)`
Main client.

### `notifier.send(message, app_name=None, parse_mode="Markdown")`
Sends a message.
- `app_name`: Optional string prefix (bolded).
- `parse_mode`: "Markdown" (default), "HTML", or None.

### `notifier.info(message)`, `warning(message)`, `error(message)`, `success(message)`
Shortcuts with emoji prefixes.

## License

MIT
