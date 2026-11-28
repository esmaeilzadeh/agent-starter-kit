#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
deb="${1:?usage: test-deb.sh <package.deb>}"
test "$(dpkg-deb --field "$deb" Package)" = askit
test "$(dpkg-deb --field "$deb" Architecture)" = all
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
dpkg-deb --extract "$deb" "$tmp/package"
export XDG_CONFIG_HOME="$tmp/config"
export XDG_DATA_HOME="$tmp/data"
export ASKIT_PREFIX="$tmp/prefix"
export PATH="$tmp/prefix/bin:$tmp/package/usr/bin:$PATH"
export GIT_ALLOW_PROTOCOL=file
launcher="$tmp/package/usr/bin/askit"
trust_fixture() {
  python3 - "$runtime/_ask/scripts/launcher-trust.py" "$PWD" <<'PY'
import importlib.util
from pathlib import Path
import sys

spec = importlib.util.spec_from_file_location('trust', sys.argv[1])
trust = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trust)
root = Path(sys.argv[2])
directory, _ = trust._record_paths(root)
trust._store(directory / 'trust.json', {'schema': 'askit-project-trust/v1',
             'root': str(root), 'digest': trust.identity(root)['digest']})
PY
}
"$launcher" --version
runtime="$tmp/data/askit/kit"
test -d "$runtime/.git"
test -f "$runtime/_ask/scripts/shared-binding.py"
test -f "$runtime/_ask/ui/workbench_tests.py"
test "$(git -C "$runtime" rev-list --count HEAD)" = 1
test "$("$launcher" --version)" = "askit v$(dpkg-deb --field "$deb" Version)"
test -s "$runtime/release-source-commit"
test ! -e "$runtime/.cursor"
test ! -e "$runtime/.codex/hooks.json"
objects="$(git -C "$runtime" rev-list --objects --all)"
if grep -Eq ' (work|specs|_ask/tests|_ask/spec|\.github)(/|$)|/(benchmark[^/]*|requirements-test\.txt)$' <<< "$objects"; then
  echo 'FAIL: package contains development files or source history' >&2
  exit 1
fi
"$launcher" verify-release-cache
git init -q "$tmp/project"
cd "$tmp/project"
printf '# Project instructions\n' > AGENTS.md
printf 'Project content\n' > README.md
"$launcher" install --skip-prepare "$PWD"
test ! -e _ask
test ! -e .agents/ask
test -f .ask/binding.json
grep -Fxq '# Project instructions' AGENTS.md
"$launcher" session > "$tmp/session"
grep -Fq 'AskIt session instructions' "$tmp/session"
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
schema: ask-checkplan/v1
no_production_datastore: true
adapters: []
checks:
  - id: client-tests
    tier: mandatory
    command: python3 -m unittest discover -s tests
YAML
git -c user.name=Fixture -c user.email=fixture@example.invalid add .
git -c user.name=Fixture -c user.email=fixture@example.invalid commit -qm 'Client code and AskIt binding'
trust_fixture
"$launcher" verify
printf 'def total(a, b): return a - b\n' > app.py
trust_fixture
if "$launcher" verify; then
  echo 'FAIL: package verifier accepted broken client code' >&2
  exit 1
fi
echo 'PASS: package seeds one shared Git checkout and binds a project offline'
