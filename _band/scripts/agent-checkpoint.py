#!/usr/bin/env python3
"""Save and read concise operational checkpoints for agent assignments."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import os
from pathlib import Path
import re
import stat
import sys

from inner_loop.checkpoint import _atomic_write


INTERVAL_ENV = "BAND_SUBAGENT_CHECKPOINT_INTERVAL_SECONDS"
LEGACY_INTERVAL_ENV = "ASK_SUBAGENT_CHECKPOINT_INTERVAL_SECONDS"
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*\Z")
STATUSES = ("running", "waiting", "interrupted", "complete")


def _now() -> datetime:
    return datetime.now(timezone.utc)


def interval() -> int:
    raw = os.environ.get(INTERVAL_ENV, os.environ.get(LEGACY_INTERVAL_ENV, "60"))
    if not raw.isdigit() or int(raw) <= 0:
        raise ValueError(f"{INTERVAL_ENV} must be a positive integer")
    return int(raw)


def _identifier(value: str, kind: str) -> str:
    if not IDENTIFIER.fullmatch(value) or value in {".", ".."}:
        raise ValueError(f"invalid {kind}: {value!r}")
    return value


def _path(root: Path, work_id: str, actor: str, assignment_id: str | None) -> Path:
    _identifier(work_id, "work id")
    if actor == "coordinator":
        if assignment_id is not None:
            raise ValueError("coordinator does not accept an assignment id")
        filename = "coordinator.md"
    elif actor == "child":
        if assignment_id is None:
            raise ValueError("child requires an assignment id")
        _identifier(assignment_id, "assignment id")
        if assignment_id == "coordinator":
            raise ValueError("child assignment id 'coordinator' is reserved")
        filename = assignment_id + ".md"
    else:
        raise ValueError("actor must be coordinator or child")

    root = Path(root).resolve()
    path = root / "work" / work_id / "checkpoints" / filename
    current = root
    for part in path.relative_to(root).parts[:-1]:
        current = current / part
        try:
            mode = current.lstat().st_mode
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(mode):
            raise ValueError(f"refusing symlink path component: {current.relative_to(root)}")
        if not stat.S_ISDIR(mode):
            raise ValueError(f"checkpoint path component is not a directory: {current.relative_to(root)}")
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return path
    if stat.S_ISLNK(mode) or not stat.S_ISREG(mode) or mode & 0o111:
        raise ValueError(f"refusing unsafe checkpoint target: {path.relative_to(root)}")
    return path


def _updated(path: Path) -> datetime:
    lines = path.read_text(encoding="utf-8").splitlines()
    if len(lines) < 2 or not lines[1].startswith("updated: "):
        raise ValueError("checkpoint has no valid updated timestamp")
    try:
        return datetime.fromisoformat(lines[1][9:])
    except ValueError as exc:
        raise ValueError("checkpoint has no valid updated timestamp") from exc


def is_due(path: Path, seconds: int) -> bool:
    if not path.exists():
        return True
    return (_now() - _updated(path)).total_seconds() >= seconds


def save(root: Path, work_id: str, actor: str, assignment_id: str | None,
         status: str, summary: str) -> int:
    try:
        seconds = interval()
        if status not in STATUSES:
            raise ValueError("status must be running, waiting, interrupted, or complete")
        path = _path(root, work_id, actor, assignment_id)
        path.parent.mkdir(parents=True, exist_ok=True)
        # Recheck after creating parents so a replaced ancestor is refused.
        path = _path(root, work_id, actor, assignment_id)
        now = _now().astimezone(timezone.utc).isoformat(timespec="seconds")
        identity = actor if assignment_id is None else f"child:{assignment_id}"
        body = (f"# Agent checkpoint\nupdated: {now}\nwork-id: {work_id}\n"
                f"actor: {identity}\nstatus: {status}\n\n{summary.rstrip()}\n")
        _atomic_write(path, body.encode("utf-8"))
        return 0
    except (OSError, ValueError) as exc:
        print(f"agent-checkpoint: {exc}", file=sys.stderr)
        return 1


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="agent-checkpoint")
    parser.add_argument("operation", choices=("save", "read", "due"))
    parser.add_argument("--work-id", required=True)
    parser.add_argument("--actor", choices=("coordinator", "child"), required=True)
    parser.add_argument("--assignment-id")
    parser.add_argument("--status", choices=STATUSES)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        seconds = interval()
        path = _path(Path(os.environ.get("BAND_ROOT", Path.cwd())), args.work_id,
                     args.actor, args.assignment_id)
        if args.operation == "save":
            if args.status is None:
                raise ValueError("save requires --status")
            return save(Path(os.environ.get("BAND_ROOT", Path.cwd())), args.work_id,
                        args.actor, args.assignment_id, args.status, sys.stdin.read())
        if args.status is not None:
            raise ValueError("--status is valid only with save")
        if args.operation == "read":
            sys.stdout.write(path.read_text(encoding="utf-8"))
        else:
            print("true" if is_due(path, seconds) else "false")
        return 0
    except (OSError, ValueError) as exc:
        print(f"agent-checkpoint: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
