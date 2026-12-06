#!/usr/bin/env bash
# Alle Prüfungen in einem Befehl. Mit --e2e zusätzlich die Tests gegen einen echten Server.
set -euo pipefail
cd "$(dirname "$0")/.."

uv run ruff check .
uv run ruff format --check .
uv run pyright
uv run pytest -q

if [[ "${1:-}" == "--e2e" ]]; then
    uv run pytest e2e -q
fi
