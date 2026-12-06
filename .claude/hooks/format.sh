#!/usr/bin/env bash
# PostToolUse: formatiert eine geänderte Python-Datei.
file=$(jq -r '.tool_input.file_path // empty')
[[ "$file" == *.py && -f "$file" ]] || exit 0
cd "$CLAUDE_PROJECT_DIR" && uv run ruff format -q "$file"
exit 0
