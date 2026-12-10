#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
ASK="$ROOT/ask"

"$ASK" --help | grep -q 'Agent Starter Band'
"$ASK" --help | grep -q 'status'
"$ASK" --help | grep -q '.agents/band/'
grep -q 'context-audit.md' "$ROOT/.agents/band/stages/10-accept.md"
grep -q 'open' "$ROOT/.agents/band/stages/10-accept.md"
"$ASK" --help | grep -q 'setup'
"$ASK" --help | grep -q -- '--dry-run'
"$ASK" --help | grep -q -- '--commit-sha'
"$ASK" --help | grep -q -- '--work-id'
"$ASK" --help | grep -q 'completion'
"$ASK" -h | grep -q 'install'
"$ASK" | grep -q 'Usage:'
out="$("$ASK" --complete 1 ./band st)"
printf '%s\n' "$out" | grep -q start-work
out="$("$ASK" --complete 2 ./band install)"
printf '%s\n' "$out" | grep -q -- '--dry-run'
printf '%s\n' "$out" | grep -q -- '--force'
printf '%s\n' "$out" | grep -q -- '--skip-prepare'
out="$("$ASK" --complete 2 ./band record-result)"
printf '%s\n' "$out" | grep -q -- '--work-id'
printf '%s\n' "$out" | grep -q -- '--commit-sha'
out="$("$ASK" --complete 2 ./band start-work)"
printf '%s\n' "$out" | grep -q -- '--help'
out="$("$ASK" --complete 2 ./band upgrade)"
printf '%s\n' "$out" | grep -q -- '--prepare'
out="$("$ASK" completion bash)"
printf '%s\n' "$out" | grep -q '_band_kit_complete'
out="$("$ASK" completion zsh)"
printf '%s\n' "$out" | grep -q 'compdef'
for sub in check-clean start-work check-workstream status verify record-result record-run sync install upgrade prepare setup completion; do
  out="$("$ASK" --complete 2 ./band "$sub")"
  printf '%s\n' "$out" | grep -q . 
done

# Simulate Tab after "./band start" (unique) and "./band sta" (start-work + status).
# Must run in the band repo so ./band completion is not replaced by karband self-install.
# shellcheck disable=SC2034
eval "$("$ASK" completion bash)"
COMP_WORDS=(./band start)
COMP_CWORD=1
_band_kit_complete
printf '%s\n' "${COMPREPLY[@]}" | grep -q start-work
COMP_WORDS=(./band sta)
COMP_CWORD=1
_band_kit_complete
printf '%s\n' "${COMPREPLY[@]}" | grep -q start-work
printf '%s\n' "${COMPREPLY[@]}" | grep -q status

set +e
"$ASK" nosuchcmd >/dev/null 2>&1
code=$?
set -e
[[ "$code" -ne 0 ]]

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
git init -q "$TMP"
cd "$TMP"
git config user.email t@e.com
git config user.name t
echo x > README.md
git add README.md && git commit -q -m init
# invoke ask by absolute path; check-clean uses cwd git
"$ASK" check-clean

cp "$ASK" ./band
./band --help | grep -q 'Agent Starter Band'

if out="$(./band status 2>&1)"; then
  echo 'FAIL: status succeeded without the installed runtime' >&2
  exit 1
fi
printf '%s\n' "$out" | grep -Fq 'missing _band/scripts/'
printf '%s\n' "$out" | grep -Fq './band install --skip-prepare'

mkdir -p _band/scripts
cp "$ROOT/_band/scripts/access-check.sh" _band/scripts/
./band access-check

for completion_command in completion --complete; do
  if out="$(./band "$completion_command" bash 2>&1)"; then
    echo "FAIL: $completion_command succeeded without the completion library" >&2
    exit 1
  fi
  printf '%s\n' "$out" | grep -Fq 'missing _band/scripts/band-complete.sh'
done

echo "PASS: band help, dispatch, completion, and missing-runtime recovery guidance"
