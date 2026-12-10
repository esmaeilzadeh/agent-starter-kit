"""Configure startup hooks and repository instructions for client agents."""

import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from client_instructions import install


def update(path: Path, event: str, handler: dict) -> None:
    try:
        config = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ValueError(f"cannot safely update hook configuration {path}: {error}") from error
    if not isinstance(config, dict):
        raise ValueError(f"hook configuration must be an object: {path}")
    hooks = config.setdefault("hooks", {})
    if not isinstance(hooks, dict):
        raise ValueError(f"hooks must be an object: {path}")
    entries = hooks.setdefault(event, [])
    if not isinstance(entries, list) or any(not isinstance(entry, dict) for entry in entries):
        raise ValueError(f"{event} must be an array of objects: {path}")
    if handler not in entries:
        entries.append(handler)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main(root: Path) -> None:
    update(root / ".cursor/hooks.json", "sessionStart", {
        "command": ".cursor/hooks/access-preflight.sh",
    })
    update(root / ".codex/hooks.json", "SessionStart", {
        "hooks": [{
            "type": "command",
            "command": 'python3 "$(git rev-parse --show-toplevel)/_band/scripts/session-start.py" codex',
            "statusMessage": "Loading Karband workflow",
        }],
    })
    if not ((root / "karband").is_file() and (root / "_band/OWNED-PATHS.md").is_file()):
        install(root)


if __name__ == "__main__":
    try:
        main(Path(sys.argv[1]).resolve())
    except (OSError, ValueError) as error:
        sys.exit(f"karband: {error}")
