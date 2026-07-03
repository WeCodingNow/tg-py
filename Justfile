default:
    @just --list

lint:
    uv run ruff check
    uv run pyright src

fmt:
    uv run ruff format
