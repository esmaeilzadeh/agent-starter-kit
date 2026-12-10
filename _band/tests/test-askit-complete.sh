#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
KARBAND="$ROOT/karband"
chmod +x "$KARBAND"
export KARBAND_SKIP_COMPLETION_INSTALL=1

# Installed launcher help and completion do not dispatch to ./ask.
out="$("$KARBAND" --help)"
printf '%s\n' "$out" | grep -q 'Agent Starter Band'
out="$("$KARBAND" --complete 1 karband sta)"
printf '%s\n' "$out" | grep -q start-work
out="$("$KARBAND" completion bash)"
printf '%s\n' "$out" | grep -q karband

# Git repo without the band: help and completion remain installed behavior.
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
git init -q "$TMP"
cd "$TMP"
git config user.email t@e.com
git config user.name t
echo x > README.md
git add README.md && git commit -q -m init
out="$("$KARBAND" --help 2>&1 || true)"
printf '%s\n' "$out" | grep -q 'installed launcher'
! printf '%s\n' "$out" | grep -q 'no ./band'
! printf '%s\n' "$out" | grep -q start-work
out="$("$KARBAND" --complete 1 karband)"
printf '%s\n' "$out" | grep -q self-install
! printf '%s\n' "$out" | grep -q setup
! printf '%s\n' "$out" | grep -q start-work

# Ask-based repo with a broken ./ask: --complete still uses the bundled catalog.
mkdir -p "$TMP/_band"
cat > "$TMP/ask" <<'OLD'
#!/bin/sh
echo "old ask" >&2
exit 2
OLD
chmod +x "$TMP/ask"
out="$("$KARBAND" --complete 1 ./band sta)"
printf '%s\n' "$out" | grep -q start-work
printf '%s\n' "$out" | grep -q status

# sta is a prefix of both start-work and status (Tab will list both).
out="$("$KARBAND" --complete 1 ./band start)"
printf '%s\n' "$out" | grep -q start-work

echo "PASS: karband help and completion stay in the installed launcher"
