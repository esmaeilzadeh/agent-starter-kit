#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"
PYTHONPATH="$ROOT/.agents/band${PYTHONPATH:+:$PYTHONPATH}" \
  python3 -m unittest _band.tests.test_workflow_refs_e2e
