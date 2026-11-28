"""Load shared workflow defaults with repository-owned customizations."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess

RUNTIME = Path(__file__).resolve().parents[2]
SCHEMA = 'askit-binding/v1'


def binding(root: Path) -> dict:
    path = root / '.ask/binding.json'
    if path.is_symlink():
        raise ValueError('AskIt binding must be a regular file')
    try:
        value = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as error:
        raise ValueError('missing or invalid AskIt binding; run askit install in this repository') from error
    if not isinstance(value, dict) or value.get('schema') != SCHEMA:
        raise ValueError('incompatible AskIt binding; run askit upgrade')
    return value


def project_root() -> Path:
    result = subprocess.run(['git', 'rev-parse', '--show-toplevel'],
                            check=True, text=True, capture_output=True)
    root = Path(result.stdout.strip()).resolve()
    binding(root)
    return root


def render(text: str, root: Path) -> str:
    # Match path tokens, leaving consumer-owned .agents/ask.local paths intact.
    def resolve(match):
        name = match.group()
        if name.startswith('_ask/policies/'):
            local = root / '.agents/ask.local/policies' / name.removeprefix('_ask/policies/')
            if local.is_file():
                return str(local)
        return str(RUNTIME / name)
    text = re.sub(r'(?<![\w/])(?:\.agents/ask|_ask)/(?:[A-Za-z0-9_.*/-]+)?', resolve, text)
    return text.replace('./ask ', 'askit ').replace('`./ask`', '`askit`')


def workflow(root: Path, stage: str | None = None) -> str:
    binding(root)
    if stage:
        if not re.fullmatch(r'(?:[0-9]{2}-)?[a-z][a-z-]*', stage):
            raise ValueError('invalid stage name')
        default = RUNTIME / ('.agents/ask/stages' if re.match(r'\d\d-', stage) else '_ask/cursor-commands') / (stage + '.md')
        local = root / '.agents/ask.local/stages' / (stage + '.md')
    else:
        default = RUNTIME / '.agents/ask/session.md'
        local = root / '.agents/ask.local/session.md'
    text = render(default.read_text(encoding='utf-8'), root)
    if local.is_file():
        text += '\n\n# Repository customization (overrides shared defaults for this project)\n\n' + local.read_text(encoding='utf-8')
    return text
