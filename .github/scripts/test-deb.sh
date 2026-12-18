#!/usr/bin/env bash
set -euo pipefail
scripts="$(cd "$(dirname "$0")" && pwd)"
export PYTHONDONTWRITEBYTECODE=1
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
deb="${1:?usage: test-deb.sh <package.deb>}"
test "$(dpkg-deb --field "$deb" Package)" = karband
test "$(dpkg-deb --field "$deb" Architecture)" = "$(dpkg --print-architecture)"
if dpkg-deb --field "$deb" Depends | grep -Eq '(^|[, ])python'; then
  echo 'FAIL: package depends on host Python' >&2
  exit 1
fi
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
dpkg-deb --extract "$deb" "$tmp/package"
test -s "$tmp/package/usr/share/doc/karband/copyright"
test ! -d "$tmp/package/usr/lib/karband/python/include"
test ! -d "$tmp/package/usr/lib/karband/python/lib/python3.12/site-packages"
test ! -d "$tmp/package/usr/lib/karband/python/lib/python3.12/test"
export XDG_CONFIG_HOME="$tmp/config"
export XDG_DATA_HOME="$tmp/data/"
export XDG_CACHE_HOME="$tmp/cache"
export KARBAND_PREFIX="$tmp/prefix"
export HOME="$tmp/home"
mkdir "$HOME"
# Every package path must work even when the host Python is unusable.
mkdir "$tmp/blocked-host"
printf '#!/bin/sh\necho "FAIL: host Python was invoked" >&2\nexit 99\n' > "$tmp/blocked-host/python3"
chmod +x "$tmp/blocked-host/python3"
export PATH="$tmp/prefix/bin:$tmp/package/usr/bin:$tmp/blocked-host:$PATH"
export GIT_ALLOW_PROTOCOL=file
launcher="$tmp/package/usr/bin/karband"
trust_fixture() {
  "$tmp/package/usr/lib/karband/python/bin/python3" - "$runtime/_band/scripts/launcher-trust.py" "$PWD" <<'PY'
import importlib.util
from pathlib import Path
import sys

spec = importlib.util.spec_from_file_location('trust', sys.argv[1])
trust = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trust)
root = Path(sys.argv[2])
directory, _ = trust._record_paths(root)
trust._store(directory / 'trust.json', {'schema': 'karband-project-trust/v1',
             'root': str(root), 'digest': trust.identity(root)['digest']})
PY
}
"$launcher" --version
# The user-local launcher must also select Python without inherited package PATH.
"$tmp/prefix/bin/karband" --version
# Updating an existing cache must restore the interpreter binding before exiting.
rm "$tmp/data/karband/python"
"$launcher" update
"$tmp/prefix/bin/karband" --version
runtime="$tmp/data/karband/band"
test -d "$runtime/.git"
test -f "$runtime/_band/scripts/shared-binding.py"
test -f "$runtime/_band/ui/workbench_tests.py"
test "$(git -C "$runtime" rev-list --count HEAD)" = 1
test "$("$launcher" --version)" = "karband v$(dpkg-deb --field "$deb" Version)"
test -s "$runtime/release-source-commit"
test ! -e "$runtime/.cursor"
test ! -e "$runtime/.codex/hooks.json"
objects="$(git -C "$runtime" rev-list --objects --all)"
if grep -Eq ' (work|specs|_band/tests|_band/spec|\.github)(/|$)|/(benchmark[^/]*|requirements-test\.txt)$' <<< "$objects"; then
  echo 'FAIL: package contains development files or source history' >&2
  exit 1
fi
"$launcher" verify-release-cache
git init -q "$tmp/project"
cd "$tmp/project"
printf '# Project instructions\n' > AGENTS.md
printf 'Project content\n' > README.md
"$launcher" install --skip-prepare "$PWD"
test ! -e _band
test ! -e .agents/band
test -f .band/binding.json
grep -Fxq '# Project instructions' AGENTS.md
mkdir "$tmp/no-karband"
ln -s "$(command -v sh)" "$tmp/no-karband/sh"
code=0
PATH="$tmp/no-karband" ./band status > "$tmp/missing-karband.out" 2> "$tmp/missing-karband.err" || code=$?
test "$code" = 127
test ! -s "$tmp/missing-karband.out"
grep -Fq 'This repository requires Karband' "$tmp/missing-karband.err"
grep -Fq 'https://github.com/esmaeilzadeh/agent-starter-kit#install-karband' "$tmp/missing-karband.err"
grep -Fq 'rerun ./band' "$tmp/missing-karband.err"
./band session > "$tmp/wrapper-session"
grep -Fq 'Karband session instructions' "$tmp/wrapper-session"
PYTHONHOME=/nonexistent PYTHONPATH=/nonexistent "$launcher" session > "$tmp/session"
grep -Fq 'Karband session instructions' "$tmp/session"
"$tmp/prefix/bin/karband" stage 00-explore > "$tmp/stage"
grep -Fq 'Explore' "$tmp/stage"
cp AGENTS.md "$tmp/instructions"
"$launcher" upgrade
cmp AGENTS.md "$tmp/instructions"
printf 'def total(a, b): return a + b\n' > app.py
mkdir tests
cat > tests/test_app.py <<'PY'
import unittest
from app import total

class AppTest(unittest.TestCase):
    def test_total(self):
        self.assertEqual(total(2, 3), 5)
PY
cat > .agents/verification.yaml <<'YAML'
schema: band-checkplan/v1
no_production_datastore: true
adapters: []
checks:
  - id: client-tests
    tier: mandatory
    command: python3 -m unittest discover -s tests
YAML
git -c user.name=Fixture -c user.email=fixture@example.invalid add .
git -c user.name=Fixture -c user.email=fixture@example.invalid commit -qm 'Client code and Karband binding'
trust_fixture
./band verify
cp verification-result.json "$tmp/original-verification.json"
mkdir -p work/package-logs/traceability
printf 'Stored execution output\n' > work/package-logs/traceability/run.log
git add -f work/package-logs/traceability/run.log
git -c user.name=Fixture -c user.email=fixture@example.invalid commit -qm 'Store verification log only'
./band verify > "$tmp/retained-verification.out"
grep -Fq 'verify: retained pass' "$tmp/retained-verification.out"
cmp verification-result.json "$tmp/original-verification.json"
./band verify --fresh > "$tmp/fresh-verification.out"
grep -Fq 'verify: running:' "$tmp/fresh-verification.out"
printf 'def total(a, b): return a - b\n' > app.py
trust_fixture
if "$launcher" verify; then
  echo 'FAIL: package verifier accepted broken client code' >&2
  exit 1
fi
"$tmp/package/usr/lib/karband/python/bin/python3" "$scripts/test-deb-client.py" "$tmp"
# A missing private interpreter must fail closed instead of using host Python.
mv "$tmp/package/usr/lib/karband/python" "$tmp/package/usr/lib/karband/python.hidden"
if "$tmp/prefix/bin/karband" --version > "$tmp/missing" 2>&1; then
  echo 'FAIL: missing bundled Python was accepted' >&2
  exit 1
fi
grep -Fq 'bundled Python is missing' "$tmp/missing"
mv "$tmp/package/usr/lib/karband/python.hidden" "$tmp/package/usr/lib/karband/python"
rm "$tmp/data/karband/python"
if "$tmp/prefix/bin/karband" --version > "$tmp/missing-pointer" 2>&1; then
  echo 'FAIL: missing interpreter pointer was accepted' >&2
  exit 1
fi
grep -Fq 'bundled Python is missing' "$tmp/missing-pointer"
echo 'PASS: offline package and client verification use bundled Python, with host Python blocked'
