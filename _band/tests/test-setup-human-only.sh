#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
ASK="$ROOT/ask"

"$ASK" setup --help | grep -q 'human-only'

before=""
[[ -f "$ROOT/.band.env" ]] && before="$(wc -c < "$ROOT/.band.env")"

set +e
"$ASK" setup </dev/null >/tmp/band-setup-notty.out 2>/tmp/band-setup-notty.err
code=$?
set -e
[[ "$code" -ne 0 ]]
grep -q 'human-only' /tmp/band-setup-notty.err

after=""
[[ -f "$ROOT/.band.env" ]] && after="$(wc -c < "$ROOT/.band.env")"
[[ "$before" == "$after" ]]

# verify scaffold is the same human-only class
python3 "$ROOT/_band/scripts/verify_scaffold.py" --help | grep -qi 'human-only'
set +e
python3 "$ROOT/_band/scripts/verify_scaffold.py" --root "$ROOT" </dev/null >/tmp/band-vscaf-notty.out 2>/tmp/band-vscaf-notty.err
code=$?
set -e
[[ "$code" -ne 0 ]]
grep -q 'human-only' /tmp/band-vscaf-notty.err

echo "PASS: setup --help works; non-TTY setup refuses and does not write .band.env; verify scaffold refuses non-TTY"
