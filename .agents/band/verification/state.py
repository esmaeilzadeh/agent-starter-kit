"""Retain repository check results while their verification inputs stay identical."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

from verification.environment import build_environment
from verification.traceability.contracts import digest


def schema_matches(actual, expected):
    if isinstance(actual, str) and actual.startswith('ask-'):
        actual = 'band-' + actual[4:]
    if isinstance(expected, str) and expected.startswith('ask-'):
        expected = 'band-' + expected[4:]
    return actual == expected


def _report(path):
    parts = path.parts
    return (path == Path('verification-result.json')
            or (len(parts) == 3 and parts[0] == 'work'
                and parts[2] in {'verification.json', 'result.json'})
            or (len(parts) == 4 and parts[0] == 'work' and parts[2] == 'checkpoints'
                and path.suffix == '.md')
            or (len(parts) >= 4 and parts[0] == 'work' and parts[2] == 'traceability'
                and path.suffix in {'.log', '.json'}))


def _files(root, output=None, *, clean=False):
    if clean:
        changed = subprocess.check_output(
            ['git', 'diff', 'HEAD', '--name-only', '--no-renames', '-z'], cwd=root)
        changed += subprocess.check_output(
            ['git', 'ls-files', '--others', '--exclude-standard', '-z'], cwd=root)
        for name in set(changed.split(b'\0')) - {b''}:
            relative = Path(os.fsdecode(name))
            path = root / relative
            if not (_report(relative) or path == output):
                return None
            if path.exists() and (path.is_symlink() or path.stat().st_mode & 0o111):
                return None
    names = subprocess.check_output(
        ['git', 'ls-files', '--cached', '--others', '--exclude-standard', '-z'], cwd=root)
    rows = []
    for name in sorted(set(names.split(b'\0')) - {b''}):
        relative = Path(os.fsdecode(name))
        path = root / relative
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            if not _report(relative) and path != output:
                rows.append((str(relative), 'missing'))
            continue
        if stat.S_ISREG(mode) and not mode & 0o111 and (_report(relative) or path == output):
            continue
        if not path.is_file():
            # Directory symlinks/submodules need a wider dependency view to reuse evidence.
            return None
        rows.append((str(relative), mode, os.readlink(path) if path.is_symlink() else None,
                     hashlib.sha256(path.read_bytes()).hexdigest()))
    return digest(rows)


def input_identity(root, runtime, checks, output):
    try:
        source = _files(root, output, clean=True)
        tooling = source if root == runtime else _files(runtime)
    except (OSError, subprocess.SubprocessError):
        return None
    if source is None or tooling is None:
        return None
    environments = [build_environment(os.environ, check.get('env_allow', [])) for check in checks]
    return digest({'source': source, 'runtime': tooling, 'checks': checks,
                   'environments': environments, 'python': sys.version})


def retained_result(root, sha, output, identity, checks):
    if identity is None:
        return None
    try:
        result = json.loads(output.read_text())
        previous = result['commit_sha']
        if (not schema_matches(result.get('schema'), 'band-verify-result/v1')
                or result.get('input_identity') != identity
                or result.get('result') not in {'pass', 'fail'}
                or not isinstance(previous, str) or not re.fullmatch('[0-9a-f]{40,64}', previous)):
            return None
        if subprocess.run(['git', 'merge-base', '--is-ancestor', previous, sha], cwd=root,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
            return None
        executed = result['checks']
        key = lambda check: (check.get('id', check['command']),
                             check.get('tier', 'mandatory'), check['command'])
        if [key(check) for check in executed] != [key(check) for check in checks]:
            return None
        if any(type(check['exit_code']) is not int
               or check['status'] != ('pass' if check['exit_code'] == 0 else 'fail')
               for check in executed):
            return None
        if (result['result'] == 'pass') != all(check['exit_code'] == 0 for check in executed):
            return None
        return result
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None
