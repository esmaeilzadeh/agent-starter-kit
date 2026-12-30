#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/.agents/band.local/skills"
printf 'skills:\n  bad:\n    revision: latest\n' > "$tmp/.agents/band.local/skills/manifest.yaml"
before="$(sha256sum "$tmp/.agents/band.local/skills/manifest.yaml")"
BAND_ROOT="$tmp" BAND_RUNTIME="$ROOT" bash "$ROOT/_band/skills/prepare-skills.sh" > "$tmp/output"
rg -q 'user-managed' "$tmp/output"
[[ "$(sha256sum "$tmp/.agents/band.local/skills/manifest.yaml")" == "$before" ]]
[[ ! -e "$tmp/.agents/skills" ]]
echo 'PASS: preparation leaves community skills to the user'
