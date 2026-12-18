#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

[[ -f .band.env.example ]]
if grep -Eiq 'token=.+[A-Za-z0-9]{12,}' .band.env.example; then
  echo "FAIL: .band.env.example looks like it contains a live token" >&2
  exit 1
fi
git check-ignore -q .band.env
git check-ignore -q .band/tracker-context.md
if git check-ignore -q .band.env.example; then
  echo "FAIL: .band.env.example must not be ignored" >&2
  exit 1
fi
if git check-ignore -q .band/README.md; then
  echo "FAIL: .band/README.md must not be ignored" >&2
  exit 1
fi
echo "PASS: setup env example is placeholders; secrets paths are ignored"
