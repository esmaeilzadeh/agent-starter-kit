#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PYTHONPATH="$ROOT/_band/scripts${PYTHONPATH:+:$PYTHONPATH}" python3 "$ROOT/_band/tests/inner_loop_reliability.py"
PYTHONPATH="$ROOT/_band/scripts${PYTHONPATH:+:$PYTHONPATH}" python3 -m unittest _band.tests.test_task_milestones
