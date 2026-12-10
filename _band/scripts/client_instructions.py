"""Install a mandatory workflow pointer for agents without startup hooks."""

from pathlib import Path


INSTRUCTION_FILES = ("AGENTS.md", "AGENTS.override.md", ".claude/rules/karband.md")
BEGIN = b"<!-- BEGIN Karband workflow -->"
END = b"<!-- END Karband workflow -->"
LEGACY_WORKFLOW = b"""## Required Karband workflow

Before starting or resuming any repository task, read and follow
`.agents/band/session.md` from the repository root. Use its request routing,
continuation checks, and applicable gates before editing files. If the workflow
file is missing, stop project work and report that the local Karband installation
must be restored."""
WORKFLOW = b"Before any repository work, run `karband session` and follow its required workflow; stop and report setup failure if the command fails."
BOOTSTRAP = b"\n".join((BEGIN, WORKFLOW, END, b""))
BOOTSTRAP_CRLF = BOOTSTRAP.replace(b"\n", b"\r\n")


def with_bootstrap(data: bytes) -> bytes:
    newline = b"\r\n" if b"\r\n" in data else b"\n"
    if BEGIN in data or END in data:
        if data.count(BEGIN) != 1 or data.count(END) != 1:
            raise ValueError("invalid Karband workflow block in repository instructions")
        start, end = data.index(BEGIN), data.index(END) + len(END)
        body = data[start + len(BEGIN):data.index(END)].strip()
        if body.replace(b"\r\n", b"\n") not in (WORKFLOW, LEGACY_WORKFLOW):
            raise ValueError("invalid Karband workflow block in repository instructions")
        return data[:start] + BEGIN + newline + WORKFLOW + newline + END + data[end:]
    separator = (newline if data.endswith(newline) else newline * 2) if data else b""
    return data + separator + BOOTSTRAP.replace(b"\n", newline)


def install(root: Path) -> None:
    for name in INSTRUCTION_FILES:
        path = root / name
        if name == "AGENTS.override.md" and not path.exists():
            continue
        original = path.read_bytes() if path.exists() else b""
        updated = with_bootstrap(original)
        if updated != original:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(updated)


def without_bootstrap(data: bytes) -> bytes:
    if BEGIN not in data and END not in data:
        return data
    with_bootstrap(data)  # Validate ownership before removing anything.
    start, end = data.index(BEGIN), data.index(END) + len(END)
    return data[:start] + data[end:]


CURSOR_COMMANDS = {'.cursor/hooks/access-preflight.sh', 'karband session --runtime cursor'}
CODEX_COMMANDS = {'python3 "$(git rev-parse --show-toplevel)/_band/scripts/session-start.py" codex',
                  'karband session --runtime codex'}


def without_managed_hooks(name: str, config: dict) -> dict:
    import copy
    result = copy.deepcopy(config)
    if not isinstance(result, dict) or not isinstance(result.get('hooks', {}), dict):
        raise ValueError('invalid hook configuration')
    event = 'sessionStart' if name == '.cursor/hooks.json' else 'SessionStart'
    entries = result.get('hooks', {}).get(event, [])
    if not isinstance(entries, list) or any(not isinstance(entry, dict) for entry in entries):
        raise ValueError('invalid hook entries')
    retained = []
    for entry in entries:
        if name == '.cursor/hooks.json':
            if entry.get('command') not in CURSOR_COMMANDS:
                retained.append(entry)
        else:
            hooks = entry.get('hooks', [])
            if not isinstance(hooks, list) or any(not isinstance(hook, dict) for hook in hooks):
                raise ValueError('invalid hook handlers')
            remaining = [hook for hook in hooks if hook.get('type') != 'command' or hook.get('command') not in CODEX_COMMANDS]
            if remaining or not hooks:
                retained.append(dict(entry, hooks=remaining))
    if 'hooks' in result:
        if retained:
            result['hooks'][event] = retained
        else:
            result['hooks'].pop(event, None)
        if not result['hooks']:
            result.pop('hooks')
    return result
