#!/usr/bin/env python3
"""Load shared Karband instructions against the current bound repository."""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) == 2 and sys.argv[1] in {'codex', 'cursor'}:
        # Source-checkout hooks retain their legacy local entry point.
        root = Path(__file__).resolve().parents[2]
        try:
            subprocess.run([str(root / 'band'), 'access-check'], cwd=root,
                           capture_output=True, text=True, check=True)
            context = 'Karband project access preflight passed.\n\n' + (root / '.agents/band/session.md').read_text()
        except (OSError, subprocess.SubprocessError) as error:
            detail = ((error.stdout or '') + (error.stderr or '') if isinstance(error, subprocess.CalledProcessError) else str(error))
            context = 'STOP: Karband project access preflight failed.\n' + detail
        if sys.argv[1] == 'cursor':
            print(json.dumps({'additional_context': context}))
        else:
            print(json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': context}}))
        return 0
    from shared_runtime import RUNTIME, project_root, workflow
    parser = argparse.ArgumentParser()
    parser.add_argument('--runtime', choices=('codex', 'cursor'))
    parser.add_argument('--stage')
    args = parser.parse_args()
    failed = False
    try:
        root = project_root()
        result = subprocess.run([str(RUNTIME / '_band/scripts/access-check.sh')], cwd=root,
                                capture_output=True, text=True, check=True)
        source_note = ('Source development: client Karband files are editable product code; only the separate shared installation is protected tooling. Load stages with `karband stage <name>`; project skill definitions are product files, not the active toolkit.\n'
                       if (root / 'karband').is_file() and (root / '_band/OWNED-PATHS.md').is_file() else '')
        context = (source_note + f'Karband project access preflight passed.\nClient root: {root}\n'
                   f'Shared Karband defaults: {RUNTIME}\n'
                   'Repository customizations in .agents/band.local/ apply to this project only.\n\n'
                   + workflow(root, args.stage))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        detail = ((error.stdout or '') + (error.stderr or '') if isinstance(error, subprocess.CalledProcessError)
                  else str(error))
        context = 'STOP: Karband session setup failed. Restore setup before project work.\n' + detail
        failed = True
    if args.runtime == 'codex':
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': context}}))
    elif args.runtime == 'cursor':
        print(json.dumps({'additional_context': context}))
    else:
        print(context)
    return 1 if failed and not args.runtime else 0


if __name__ == '__main__':
    raise SystemExit(main())
