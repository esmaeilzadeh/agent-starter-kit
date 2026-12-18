#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
HOME="$(mktemp -d)"
export HOME
trap 'rm -rf "$HOME"' EXIT
unset KARBAND_SKIP_COMPLETION_INSTALL
unset XDG_DATA_HOME
unset BASH_COMPLETION_USER_DIR

KARBAND_DIR="$ROOT" "$ROOT/_band/scripts/install-user-completion.sh"

[[ -f "$HOME/.local/share/karband/complete.bash" ]]
[[ -f "$HOME/.local/share/bash-completion/completions/band" ]]
[[ -f "$HOME/.local/share/bash-completion/completions/karband" ]]
grep -q karband-completion "$HOME/.bashrc"
grep -q karband-completion "$HOME/.zshrc"

# Second run does not duplicate the hook.
KARBAND_DIR="$ROOT" "$ROOT/_band/scripts/install-user-completion.sh"
[[ "$(grep -c karband-completion "$HOME/.bashrc")" -eq 1 ]]

echo "PASS: karband installs user completion files and a one-time rc hook"
