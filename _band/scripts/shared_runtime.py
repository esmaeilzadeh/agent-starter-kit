"""Load shared workflow defaults with repository-owned customizations."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess

RUNTIME = Path(__file__).resolve().parents[2]
SCHEMA = 'karband-binding/v1'


def binding(root: Path) -> dict:
    path = root / '.band/binding.json'
    if path.is_symlink():
        raise ValueError('Karband binding must be a regular file')
    try:
        value = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as error:
        raise ValueError('missing or invalid Karband binding; run karband install in this repository') from error
    if not isinstance(value, dict) or value.get('schema') != SCHEMA:
        raise ValueError('incompatible Karband binding; run karband upgrade')
    return value


def project_root() -> Path:
    result = subprocess.run(['git', 'rev-parse', '--show-toplevel'],
                            check=True, text=True, capture_output=True)
    root = Path(result.stdout.strip()).resolve()
    binding(root)
    return root


def render(text: str, root: Path) -> str:
    text = text.replace('python3 _band/scripts/model-decisions.py', 'karband model decision')
    # Match path tokens, leaving consumer-owned .agents/band.local paths intact.
    def resolve(match):
        return str(RUNTIME / match.group())
    text = re.sub(r'(?<![\w/])(?:\.agents/band|_band)/(?:[A-Za-z0-9_.*/-]+)?', resolve, text)
    return text.replace('./band ', 'karband ').replace('`./band`', '`karband`')


def workflow(root: Path, stage: str | None = None) -> str:
    binding(root)
    if stage:
        if not re.fullmatch(r'(?:[0-9]{2}-)?[a-z][a-z-]*', stage):
            raise ValueError('invalid stage name')
        default = RUNTIME / ('.agents/band/stages' if re.match(r'\d\d-', stage) else '_band/cursor-commands') / (stage + '.md')
        local = root / '.agents/band.local/stages' / (stage + '.md')
    else:
        default = RUNTIME / '.agents/band/session.md'
        local = root / '.agents/band.local/session.md'
    text = render(default.read_text(encoding='utf-8'), root)
    if local.is_file():
        text += '\n\n# Repository additions (supplement the required shared workflow)\n\n' + local.read_text(encoding='utf-8')
    if stage:
        extension = root / '.agents/band.local/skills' / ('band-' + stage) / 'SKILL.md'
        if extension.is_file():
            text += '\n\n# Repository skill additions\n\n' + extension.read_text(encoding='utf-8')
    else:
        for addition in sorted((root / '.agents/band.local/policies').glob('*.md')):
            text += (f'\nFor policy `{RUNTIME / "_band/policies" / addition.name}`, also read '
                     f'`{addition}` as repository additions; the shared policy remains required.\n')
    return text
