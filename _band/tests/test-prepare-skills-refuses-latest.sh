#!/usr/bin/env bash
set -euo pipefail
unset BAND_ROOT BAND_RUNTIME BAND_TRACEABILITY_RUNTIME_ROOT
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/_band/skills" "$TMP/_band/scripts" "$TMP/.agents/band.local/skills"
cp "$ROOT/_band/skills/prepare-skills.sh" "$TMP/_band/skills/"
cp "$ROOT/_band/skills/manifest.yaml" "$TMP/_band/skills/manifest.yaml"
cp "$ROOT/_band/skills/dependency-pins.json" "$TMP/_band/skills/dependency-pins.json"
cp "$ROOT/_band/scripts/distribution.py" "$TMP/_band/scripts/distribution.py"
cp "$ROOT/_band/scripts/schema_ids.py" "$TMP/_band/scripts/schema_ids.py"
cat > "$TMP/.agents/band.local/skills/manifest.yaml" <<'YAML'
skills:
  bad:
    source: example/skills
    revision: latest
    skill: bad
    role: test
    required: true
YAML
cd "$TMP"
set +e
SKIP_INSTALL=1 ./_band/skills/prepare-skills.sh >"$TMP/prep-out.txt" 2>"$TMP/prep-err.txt"
code=$?
set -e
if [[ "$code" -eq 0 ]]; then
  echo "FAIL: expected latest to be refused" >&2
  cat "$TMP/prep-err.txt" >&2
  exit 1
fi
grep -qi 'latest' "$TMP/prep-err.txt"
echo "PASS: prepare-skills refuses revision=latest"
