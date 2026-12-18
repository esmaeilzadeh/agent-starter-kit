#!/usr/bin/env bash
set -euo pipefail

BAND_RUNTIME="${BAND_RUNTIME:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
ROOT="${BAND_ROOT:-$BAND_RUNTIME}"
export BAND_MODEL_ROOT="${BAND_MODEL_ROOT:-$ROOT}"
PYTHON_BIN="${BAND_PYTHON:-${BAND_UI_PYTHON:-${ASK_PYTHON:-python3}}}"

declare -a streamlit_args=()
address_set=false
while (($#)); do
  case "$1" in
    --)
      streamlit_args+=("$@")
      break
      ;;
    --server.address=*)
      address="${1#*=}"
      shift
      ;;
    --server.address)
      shift
      if (($# == 0)) || [[ "$1" == --* ]]; then
        echo "ask ui: --server.address requires a value." >&2
        exit 2
      fi
      address="$1"
      shift
      ;;
    *)
      streamlit_args+=("$1")
      shift
      continue
      ;;
  esac

  if [[ "$address_set" == true ]]; then
    echo "ask ui: --server.address may be specified only once." >&2
    exit 2
  fi
  if [[ -z "$address" || "$address" == -* || "$address" == *[[:space:][:cntrl:]]* || "$address" == *"="* ]]; then
    echo "ask ui: invalid --server.address value." >&2
    exit 2
  fi
  streamlit_args+=("--server.address=$address")
  address_set=true
done

if [[ "$address_set" == false ]]; then
  streamlit_args=("--server.address=127.0.0.1" "${streamlit_args[@]}")
fi

exec "$PYTHON_BIN" -c '
import sys
try:
    from streamlit.web.cli import main
except ImportError:
    import os
    from pathlib import Path
    import shlex

    requirements = Path(sys.argv[2]).with_name("requirements.txt")
    data = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    environment = data.expanduser().absolute() / "karband/ui-venv"
    python = str(environment / "bin/python")
    print(f"ask ui: Streamlit is unavailable in {sys.executable}.", file=sys.stderr)
    print("Create a UI environment from your terminal, then launch with BAND_PYTHON:", file=sys.stderr)
    print("  " + shlex.join(["python3", "-m", "venv", str(environment)]), file=sys.stderr)
    print("  " + shlex.join([python, "-m", "pip", "install", "-r", str(requirements)]), file=sys.stderr)
    print(f"  BAND_PYTHON={shlex.quote(python)} ./band ui", file=sys.stderr)
    raise SystemExit(127)
main(prog_name="streamlit")
' run "$BAND_RUNTIME/_band/ui/streamlit_app.py" "${streamlit_args[@]}"
