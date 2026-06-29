# tg-py

A Telegram client for Python — both a library and a CLI. Import `TelegramAPI`
from `tg_py.api` to send messages from your own code, or use the bundled `tg`
command to send one from the shell, via the Telegram Bot API.

## Build

```bash
uv sync
```

## Usage

Run `tg --help` for the full list of options.

```bash
tg <msg>
```

The bot token and chat id can be passed as flags or, preferably, read from the
environment (`TG_BOT_TOKEN`, `TG_CHAT_ID`).

| Argument | Description | Default |
|---|---|---|
| `MSG` | The message text to send (positional, required) | — |
| `--token` | Telegram bot token (env: `TG_BOT_TOKEN`) | `""` |
| `--chat_id` | Target chat id (env: `TG_CHAT_ID`) | `""` |

### Examples:

```bash
# With env vars set (e.g. via direnv loading doc/.env):
tg "deploy finished ✅"

# Passing credentials explicitly:
tg "hello" --token "$TG_BOT_TOKEN" --chat_id "$TG_CHAT_ID"
```

### As a library:

```python
from tg_py.api import TelegramAPI

api = TelegramAPI(token="...", chat_id="...")
api.send_message("hello from python")
```
