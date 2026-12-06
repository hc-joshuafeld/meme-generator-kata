#!/usr/bin/env bash
# Stop: lässt den Agenten nicht aufhören, solange Lint, Format oder Typen fehlschlagen.
# Tests laufen hier bewusst nicht: Phase 2 (Tests zuerst) endet rot. Tests erzwingt die CI.
input=$(cat)
[[ "$(jq -r '.stop_hook_active // false' <<<"$input")" == "true" ]] && exit 0

cd "$CLAUDE_PROJECT_DIR" || exit 0
if git diff --quiet HEAD -- src tests e2e \
    && [[ -z "$(git ls-files --others --exclude-standard src tests e2e)" ]]; then
    exit 0
fi

if ! out=$( { uv run ruff check . && uv run ruff format --check . && uv run pyright; } 2>&1 ); then
    echo "$out" | tail -40 >&2
    echo "Lint, Format oder Typen schlagen fehl. Beheben oder dem Menschen erklären, warum nicht." >&2
    exit 2
fi
exit 0
