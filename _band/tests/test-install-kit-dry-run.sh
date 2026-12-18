#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
git init -q "$TMP"
cd "$TMP"
git config user.email t@e.com
git config user.name t
mkdir -p docs
echo consumer > docs/README.md
echo init > README.md
git add . && git commit -q -m init
out="$("$ROOT/_band/scripts/install-band.sh" --dry-run "$TMP")"
echo "$out" | grep -q 'bindings in'
# ensure dry-run did not copy _band yet
if [[ -d "$TMP/_band" ]]; then
  echo "FAIL: dry-run should not copy" >&2
  exit 1
fi
# docs untouched
grep -q consumer docs/README.md
echo "PASS: install-band dry-run excludes consumer docs"
