# TODO.md

Backlog for the project.

New work goes under **TODO** as a checkbox item with a nested sub-list spelling out
its **Definition of Done** (DoD). Keep tasks high-level and atomic, and make them
SMART — specific enough that "done" is unambiguous.

When a task's DoD is met, check it off (`- [x]`) and move it under **DONE**.

## TODO

## DONE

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

