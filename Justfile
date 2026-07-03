default:
    @just --list

lint:
    uv run ruff check

fmt:
    uv run ruff format
