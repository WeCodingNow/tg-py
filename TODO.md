# TODO.md

Backlog for the project.

New work goes under **TODO** as a checkbox item with a nested sub-list spelling out
its **Definition of Done** (DoD). Keep tasks high-level and atomic, and make them
SMART — specific enough that "done" is unambiguous.

When a task's DoD is met, check it off (`- [x]`) and move it under **DONE**.

## TODO

- [ ] **Sync the `test` dependency group by default** — `uv sync` only
  installs the `dev` group by default, so `pytest`/`responses` aren't
  installed unless `uv sync --group test` is run explicitly, which makes
  `uv run pytest` fail out of the box.
  - `uv sync` with no flags installs both `dev` and `test` groups (e.g. via
    `[tool.uv] default-groups`), or the two groups are merged.
  - `uv run pytest` and a whole-repo `pyright` pass (including `tests/`)
    both work immediately after a fresh `uv sync`.

## DONE

- [x] **Remove `setup_tg_client`**
  - `setup_tg_client()` is gone — it duplicated `TelegramAPI.__init__` and
    baked env-var resolution into the library instead of leaving it to the
    call site.
  - `Choices` and `Answer` now require an explicit `client: TelegramAPI`
    instead of falling back to env vars when none is given.
  - Consumers (the `tg` CLI, `cc-tg-hook`) resolve `TG_BOT_TOKEN`/
    `TG_CHAT_ID`/`TG_PROXY` themselves and construct `TelegramAPI` directly.

- [x] **Add `parse_mode` and message truncation to `TelegramAPI`**
  - `send_message` and `send_message_with_keyboard` accept an optional
    `parse_mode` keyword arg, sent through to the Bot API when set.
  - Both methods truncate outgoing text to `TelegramAPI.MAX_MESSAGE_LENGTH`
    (4000 chars) so callers can't hit Telegram's 4096-char hard limit.
  - Existing plain-text callers (the `tg` CLI) are unaffected — `parse_mode`
    defaults to unset.

- [x] **Add interactive input mode**
  - Running `tg` with no message argument prompts the user instead of erroring.
  - The user can choose between a set of predefined options to send, or enter
    freeform text as a reply.
  - The selected option or freeform text is sent via `TelegramAPI.send_message`.

## DONE

- [x] **Add integration tests**
  - Tests for basic send message capability.
  - Tests for configurable proxy.

- [x] **Make the SOCKS5 proxy configurable**
  - The proxy is no longer hardcoded in `api.py` (currently `PROXY = "localhost:3128"`).
  - A `--proxy` CLI option (with a matching env var, e.g. `TG_PROXY`) sets the
    SOCKS5 proxy; when unset, requests go out without a proxy.
  - `tg "hello"` works both with and without a proxy configured.

