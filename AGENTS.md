# AGENTS.md

Context and binding rules for AI agents (Claude Code and any other automated
contributor) working in this repository. The **context** describes what the
project is and how to build and test it; the **working rules** are binding
constraints, not suggestions.

This file is the single source of truth for agents. (Human-facing docs live in
`README.md`; the backlog lives in `TODO.md`.)

---

## Project context

### What this is

`tg-py` is a Telegram client that is **both a library and a CLI**. The library
(`TelegramAPI` in `tg_py.api`) wraps the Telegram Bot API for use from other
Python code; the `tg` command is a thin console-script frontend on top of it.
Today the headline capability is sending a message to a chat, reading the bot
token and chat id from flags or environment variables.

### Project status

Greenfield / early. The send-a-message path works end to end through both faces:
the `TelegramAPI.send_message` library call and the `tg "<msg>"` command, which
post to `sendMessage` via the Bot API (over a SOCKS proxy). There are no tests
yet, no integration harness, and no `python -m tg_py` entry point. The package
scaffold (`src/` layout, `pyproject.toml`, console-script entry) is in place.

### Core decisions

- **Language:** Python
- **Stack:** uv-managed package at `src/tg_py/` (src layout, `uv_build` backend)
  exposing both an importable library (`tg_py.api`) and a `tg` console script

- **CLI framework:** [`click`](https://click.palletsprojects.com/) — the `tg`
  console script is wired to `tg_py.cli:cli`.
- **HTTP:** [`requests`](https://requests.readthedocs.io/) with the `socks`
  extra; requests are sent through a SOCKS proxy (`PROXY` in `api.py`).
- **Config via env:** the token and chat id come from `TG_BOT_TOKEN` and
  `TG_CHAT_ID` (see `--token` / `--chat_id` options). `direnv` (`.envrc`) loads
  them from `doc/.env` for local development.
- **Python:** requires `>=3.14` (`.python-version` pins `3.14`).

### Architecture & the central tension

Thin layering: `cli.py` parses arguments and delegates to `TelegramAPI`
(`api.py`), which owns all HTTP and Bot-API knowledge. `TelegramAPI` is the
public library surface and must stay usable on its own — keep transport and
endpoint details inside it, and keep the CLI layer (and any `click`/argument
concerns) out of it. The CLI is one consumer of the library, not the other way
around.

### Invariants — things to get right

- Secrets (bot token, chat id) come from env/flags and must never be committed.
  `doc/.env` is local-only.
- Every Bot-API call checks for failure (`raise_for_status()`); a non-2xx
  response is an error, not a silent no-op.

### Commands

Use `just` for all development tasks (`just` with no args lists available targets):

```bash
just lint    # ruff check
just fmt     # ruff format
```

Direct commands (for reference):

```bash
# setup:            uv sync
# run:              uv run tg <args>
# unit tests:       uv run pytest
# buildable check:  uv sync resolves and `import tg_py` succeeds
```

### Testing strategy

All tests run with `uv run pytest`. There are no real network calls and no
Docker containers; the Bot API is simulated with HTTP mocks.

- **Unit tests** test pure logic (argument parsing, URL construction, response
  handling) with no I/O.
- **HTTP-level tests** exercise `TelegramAPI` and the `tg` CLI end-to-end
  against a fake Bot API endpoint. The preferred library is
  [`responses`](https://github.com/getsentry/responses) — it intercepts calls
  at the `requests` adapter layer with no server process required. When
  black-box CLI testing (spawning the real `tg` process) is needed,
  [`pytest-httpserver`](https://pytest-httpserver.readthedocs.io/) spins up a
  real local TCP server and works with any HTTP client.

Neither layer exists yet; standing them up is on the backlog (`TODO.md`).

### Domain notes (optional)

- The Bot API base is `https://api.telegram.org/bot<token>`; `TelegramAPI`
  builds per-method URLs from it (e.g. `…/sendMessage`).
- `doc/tg.http` is a hand-runnable REST-client scratchpad mirroring the
  `sendMessage` call — handy for poking the API outside the CLI.

---

## Working rules (binding)

These apply to every agent change. They are defaults; a project may override a
specific rule by saying so explicitly in the **Project context** above.

### Backlog: track work in `TODO.md`

Outstanding work lives in `TODO.md` as checkbox tasks, each with a nested **DoD**
(Definition of Done). Pick up work from there, record newly discovered work there,
and check tasks off (moving them to **DONE**) only when their DoD is met.

### Git workflow

#### 1. Branch model: worktrees → `dev`, never `main`

Agents must **never** commit directly to `main` or to the branch checked out in
the main working directory. All agent development happens in a **git worktree**
on its own branch.

- Create a worktree on its own branch before making any change that will be
  committed.
- `dev` is the integration branch for agent work. An agent **may land its own
  finished worktree branch onto `dev`** — no review gate is required for `dev`.
- **Integrate by rebasing, never with merge commits.** History must stay
  linear: rebase the worktree branch onto the tip of `dev`, then fast-forward
  `dev` onto it. In this repo "merge into `dev`" always means this rebase +
  fast-forward, never a merge commit.
- Never rebase, fast-forward, or commit to `main`. `main` only advances through
  a separate, deliberate promotion of `dev`, outside the agent workflow.

#### 2. Commit titles follow Conventional Commits

Every commit title (the first line) MUST follow the
[Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)
specification. Compacted rules:

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

- **type** — required, lowercase noun. Common types:
  - `feat` — a new feature.
  - `fix` — a bug fix.
  - `docs` — documentation only.
  - `refactor` — code change that neither fixes a bug nor adds a feature.
  - `test` — adding or fixing tests.
  - `chore` — build, tooling, deps, or other housekeeping.
- **scope** — optional noun in parentheses naming the affected area, e.g.
  `fix(parser):`.
- **`!`** — put a `!` before the colon to mark a breaking change, e.g.
  `feat(api)!:`.
- **description** — required, follows `: ` (colon + space); short imperative
  summary of the change.
- **body** — optional; starts one blank line after the title; free-form
  paragraphs explaining what and why.
- **footers** — optional; one blank line after the body; `Token: value` form
  (whitespace in the token replaced by `-`, e.g. `Reviewed-by:`).
- **breaking changes** — signaled either by `!` in the prefix or a
  `BREAKING CHANGE: <description>` footer. The token `BREAKING CHANGE` MUST be
  uppercase.

#### 3. Commits are atomic and at least buildable

Each commit must stand on its own:

- No "WIP", "tmp", or half-finished states.
- Every commit MUST be **at least buildable** (the project's build command
  succeeds — see **Commands** above).
- Integration and other tests MAY fail at a given commit, but the code must
  compile and the commit must represent one coherent, self-contained change.
- Split unrelated changes into separate commits.

### Working rhythm

- Read the **Project context** above before changing code.
- Use `just` to run lint and format tasks — `just lint` and `just fmt`.
- Track work in `TODO.md`; give each task a DoD and check it off only when met.
- When a decision isn't settled by this doc, ask rather than guess; when it is,
  proceed without asking.
