"""Migrate legacy AskIt Git authority refs without discarding divergent state."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import fcntl
from pathlib import Path
import subprocess


LEGACY_PREFIXES = (
    "refs/ask/accepted-tests-history/",
    "refs/ask/accepted-tests/",
    "refs/ask/evidence/",
    "refs/ask/inner-loop/",
    "refs/ask/quarantine/",
    "refs/ask/references/",
    "refs/ask/source-recovery/",
    "refs/ask/test-candidates/",
)


class RefNamespaceError(RuntimeError):
    pass


@contextmanager
def lock_references(common: Path):
    """Lock both generations so old and new clients serialize during migration."""
    streams = []
    try:
        for directory in ("ask-locks", "band-locks"):
            path = common / directory / "references.lock"
            path.parent.mkdir(parents=True, exist_ok=True)
            stream = path.open("a+b")
            fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
            streams.append(stream)
        yield
    finally:
        for stream in reversed(streams):
            fcntl.flock(stream.fileno(), fcntl.LOCK_UN)
            stream.close()


def _git(root: Path, *args: str, input: str | None = None):
    result = subprocess.run(["git", *args], cwd=root, input=input, capture_output=True, text=True)
    if result.returncode:
        detail = result.stderr.strip()
        raise RefNamespaceError(detail or f"git {' '.join(args)} failed")
    return result.stdout


def _common_dir(root: Path) -> Path:
    value = Path(_git(root, "rev-parse", "--git-common-dir").strip())
    return value if value.is_absolute() else (root / value).resolve()


def _legacy_target(name: str) -> str:
    for prefix in LEGACY_PREFIXES:
        if name.startswith(prefix):
            return "refs/band/" + name[len("refs/ask/"):]
    raise RefNamespaceError(f"unsupported legacy authority ref: {name}")


def migrate_refs(root: Path) -> list[tuple[str, str]]:
    root = Path(root).resolve()
    try:
        _git(root, "rev-parse", "--git-dir")
    except (OSError, RefNamespaceError) as exc:
        raise RefNamespaceError("project ref migration requires a Git worktree") from exc
    common = _common_dir(root)
    with lock_references(common):
        rows = _git(root, "for-each-ref", "--format=%(refname) %(objectname) %(symref)", "refs/ask").splitlines()
        moves = []
        for row in rows:
            name, commit, symref = row.split(" ", 2)
            if symref:
                raise RefNamespaceError(f"cannot migrate symbolic authority ref: {name}")
            target = _legacy_target(name)
            symbolic = subprocess.run(["git", "symbolic-ref", "--quiet", target], cwd=root,
                                      capture_output=True, text=True)
            if symbolic.returncode == 0:
                raise RefNamespaceError(f"cannot migrate onto symbolic authority ref: {target}")
            if symbolic.returncode != 1:
                raise RefNamespaceError(f"cannot inspect destination authority ref: {target}")
            existing = subprocess.run(["git", "rev-parse", "--verify", target], cwd=root,
                                      capture_output=True, text=True)
            if existing.returncode == 0 and existing.stdout.strip() != commit:
                raise RefNamespaceError(f"authority ref collision: {name} and {target} point to different commits")
            moves.append((name, target, commit, existing.returncode == 0))
        if not moves:
            return []
        commands = ["start"]
        for old, new, commit, exists in moves:
            if not exists:
                commands.append(f"create {new} {commit}")
            commands.append(f"delete {old} {commit}")
        commands.extend(("prepare", "commit", ""))
        _git(root, "update-ref", "--stdin", input="\n".join(commands))
        return [(old, new) for old, new, _commit, _exists in moves]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("migrate", choices=("migrate",))
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args(argv)
    moves = migrate_refs(args.root)
    for old, new in moves:
        print(f"migrated {old} -> {new}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RefNamespaceError) as error:
        raise SystemExit(f"karband: {error}") from error
