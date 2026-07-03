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
| `--proxy` | SOCKS proxy URL (env: `TG_PROXY`), e.g. `socks5h://localhost:3128` | — |
| `--strict/--no-strict` | Only accept predefined choices; reject freeform replies (default: strict) | strict |

### Examples:

```bash
# With env vars set (e.g. via direnv loading doc/.env):
tg "deploy finished ✅"

# Passing credentials explicitly:
tg "hello" --token "$TG_BOT_TOKEN" --chat_id "$TG_CHAT_ID"
```

### Interactive choices

Embed a `<choices>` block in the message to turn `tg` into a blocking prompt.
The bot sends the question with inline keyboard buttons, waits until the user
clicks one (or types a matching reply), then exits with the chosen text on
stdout.

```bash
RESULT=$(tg "Deploy to prod? <choices><ch>Yes</ch><ch>No</ch></choices>")
echo "$RESULT"   # prints the option the user clicked, e.g. "Yes"
```

With `--no-strict`, freeform text replies are also accepted (not just the
predefined buttons):

```bash
BRANCH=$(tg "Which branch? <choices><ch>main</ch><ch>dev</ch></choices>" --no-strict)
```

### As a library:

```python
from tg_py.api import TelegramAPI

api = TelegramAPI(token="...", chat_id="...")
api.send_message("hello from python")
```

For interactive prompts, use the higher-level helpers:

```python
import os

from tg_py import Answer, Choices
from tg_py.api import TelegramAPI

client = TelegramAPI(
    token=os.environ["TG_BOT_TOKEN"],
    chat_id=os.environ["TG_CHAT_ID"],
    proxy=os.environ.get("TG_PROXY"),
)

# Send inline keyboard buttons, block until the user clicks one
choice = Choices(
    ["Deploy", "Abort"],
    message="Ready to deploy?",
    client=client,
).execute()
print(choice)  # e.g. "Deploy"

# With strict=False, freeform text replies are also accepted
branch = Choices(
    ["main", "dev"],
    message="Which branch?",
    strict=False,
    client=client,
).execute()

# Freeform question — any reply is returned
note = Answer("Leave a note for the log:", client=client).execute()
```
