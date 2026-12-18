#!/usr/bin/env bash
# Smoke: explore-map handoff gate concept + verify prints SHA
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# Fresh client with shared-runtime bindings
git init -q "$TMP"
cd "$TMP"
git config user.email t@e.com
git config user.name t
echo x > README.md
git add . && git commit -q -m init
SKIP_INSTALL=1 "$ROOT/_band/scripts/install-band.sh" --skip-prepare "$TMP" >/dev/null
cd "$TMP"
# Need clean tree after install
git add -A && git commit -q -m "install kit" || true
git branch develop
git checkout -q develop
export BAND_ROOT="$TMP"

# Seed accepted spec + start work
mkdir -p specs/current
cat > specs/current/demo.md <<'SPEC'
# Specification: demo
## Status
CURRENT
## Goal
smoke
## Acceptance criteria
- works
SPEC
git add specs && git commit -q -m "spec"

"$ROOT/band" start-work smoke-demo
# 00 creates the map (start-work does not seed it)
cp "$ROOT/_band/templates/explore-map.md" work/smoke-demo/explore-map.md
# Fill handoff
python3 - <<'PY'
from pathlib import Path
p=Path('work/smoke-demo/explore-map.md')
t=p.read_text()
t=t.replace('## Handoff to Intent\n\n','## Handoff to Intent\n\nDestination clear: smoke demo What/Why owned.\n\n',1)
# ensure non-empty handoff section content
p.write_text(t)
PY
# Check handoff non-empty
python3 - <<'PY'
from pathlib import Path
import re,sys
t=Path('work/smoke-demo/explore-map.md').read_text()
m=re.search(r'## Handoff to Intent\n+(.*?)(\n## |\Z)', t, re.S)
body=(m.group(1) if m else '').strip()
# strip HTML comments
body=re.sub(r'<!--.*?-->','',body,flags=re.S).strip()
if not body:
    sys.exit('empty handoff')
print('handoff ok')
PY

git add work && git commit -q -m "explore handoff" || true
if "$ROOT/band" check-workstream smoke-demo >/dev/null 2>&1; then
  echo 'FAIL: implementation gate accepted an intent without explicit human confirmation' >&2
  exit 1
fi
"$ROOT/band" confirm-intent --work-id smoke-demo --response 'I approve these defaults are OK'
git add work && git commit -q -m "confirm complete intent and assumptions"
test -n "$(git ls-files work/smoke-demo/traceability/model-state)"
"$ROOT/band" check-workstream smoke-demo
# Do not invoke full verify.sh here — it would re-run this smoke test.
sha=$(git rev-parse HEAD)
test -n "$sha"
# Handoff smoke does not execute behavior verification and cannot record pass.
if "$ROOT/band" record-result --work-id smoke-demo --commit-sha "$sha" --result pass >/dev/null 2>&1; then
  echo 'FAIL: bare handoff cannot record a verified pass' >&2
  exit 1
fi
"$ROOT/band" record-result --work-id smoke-demo --commit-sha "$sha" --result handoff-checked
test -f work/smoke-demo/result.json
echo "PASS: workstream smoke Explore handoff to verify SHA"
