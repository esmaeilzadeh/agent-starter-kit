#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
KARBAND="$ROOT/karband"
# Verification sets BAND_ROOT to the candidate checkout. This test deliberately
# exercises separate consumer directories, so let each command resolve from
# its working directory instead of writing generated projections into the kit.
unset BAND_ROOT BAND_RUNTIME
export KARBAND_ROOT="$ROOT"
export KARBAND_SKIP_SETUP=1
export KARBAND_SKIP_COMPLETION_INSTALL=1
export KARBAND_INSTALL_FLAGS=--skip-prepare

# Non-git folder: refuse. Do not overlay. Do not dump kit commands.
NONE="$(mktemp -d)"
trap 'rm -rf "$NONE"' EXIT
cd "$NONE"
set +e
out="$("$KARBAND" status 2>&1)"
code=$?
set -e
[[ "$code" -ne 0 ]]
printf '%s\n' "$out" | grep -qi 'non-git'
! printf '%s\n' "$out" | grep -q start-work
[[ ! -e "$NONE/band" ]]
[[ ! -d "$NONE/_band" ]]

# Git repo without the kit: no silent overlay, no command catalog.
TMP="$(mktemp -d)"
trap 'rm -rf "$NONE" "$TMP"' EXIT
git init -q "$TMP"
cd "$TMP"
git config user.email t@e.com
git config user.name t
echo app > README.md
git add README.md && git commit -q -m init

set +e
out="$("$KARBAND" status 2>&1)"
code=$?
set -e
[[ "$code" -ne 0 ]]
printf '%s\n' "$out" | grep -q 'not Karband-based'
! printf '%s\n' "$out" | grep -q start-work
[[ ! -e "$TMP/band" ]]
[[ ! -d "$TMP/_band" ]]

help="$("$KARBAND" --help 2>&1 || true)"
printf '%s\n' "$help" | grep -q 'installed launcher'
! printf '%s\n' "$help" | grep -q start-work
! printf '%s\n' "$help" | grep -q 'no ./band'

# Explicit overlay does not imply trust; commands stay gated until that choice.
set +e
out="$(KARBAND_ADD_BAND=1 "$KARBAND" status 2>&1)"
code=$?
set -e
[[ "$code" -ne 0 ]]
printf '%s\n' "$out" | grep -q 'rerun your command'
[[ -x "$TMP/band" ]]
[[ ! -d "$TMP/_band" ]]
[[ -f "$TMP/.band/binding.json" ]]
! git check-ignore -q band
if git check-ignore -q .codex/hooks.json; then
  echo 'FAIL: shared Codex hooks must stay trackable' >&2
  exit 1
fi
! git check-ignore -q AGENTS.md
git add . && git commit -qm 'Keep project configuration only'
git clone -q . "$NONE/fresh"
cd "$NONE/fresh"
[[ -x band && ! -d _band && -e AGENTS.md && -e .band/binding.json ]]
[[ -n "$(git ls-files -- .codex/hooks.json .cursor .claude .opencode .agents/skills)" ]]
"$KARBAND" session > "$NONE/session"
grep -q 'Karband session instructions' "$NONE/session"
"$KARBAND" access-check
[[ -z "$(git status --porcelain)" ]]

echo "PASS: first-run karband gates on Git and confirmation, then installs portable repository bindings"
