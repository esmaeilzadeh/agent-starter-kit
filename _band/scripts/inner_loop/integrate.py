from __future__ import annotations

import subprocess
from pathlib import Path
from .schema_ids import schema_matches
from engineering_model.workflow import _refuse, adopted, branch_work_id, validate_candidate, workflow_admission
from engineering_model.admission import validate_current
from engineering_model.actions import Refused
from engineering_model.validation import SCHEMA_V2


class Forbidden(RuntimeError):
    pass


class Escalate(RuntimeError):
    pass


def _run(root: Path, args: list[str], check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=root, check=check, capture_output=True, text=True)


def integrate(root: Path, task_ref: str, method: str = "ff-only", *, work_id=None,
              selected_task_id=None, selected_execution=None, delivery_task_id=None) -> str:
    selected_work = work_id or branch_work_id(root)
    if (adopted(root, selected_work) and selected_task_id is None
            and selected_execution is None and delivery_task_id is None):
        _snapshot, diagnostics = validate_current(root, selected_work)
        _refuse(diagnostics)
        if schema_matches(_snapshot.document.get('schema'), SCHEMA_V2):
            raise Refused('EM015_TASK_ID', 'adopted v2 Task integration requires an explicit selected Task identity')
    with workflow_admission(root, selected_work, selected_task_id=selected_task_id,
                            selected_execution=selected_execution, delivery_task_id=delivery_task_id):
        return _integrate(root, task_ref, method, selected_work, selected_task_id,
                          selected_execution, delivery_task_id)


def _integrate(root: Path, task_ref: str, method: str, work_id, selected_task_id=None,
               selected_execution=None, delivery_task_id=None) -> str:
    if method != "ff-only":
        raise Forbidden(f"{method} onto coordinator is forbidden")
    candidate = validate_candidate(root, work_id, task_ref, selected_task_id=selected_task_id,
                                   selected_execution=selected_execution, delivery_task_id=delivery_task_id)
    _run(root, ["git", "merge", "--ff-only", candidate])
    sha = _run(root, ["git", "rev-parse", "HEAD"]).stdout.strip()
    return sha


def resume(root: Path, coordinator_sha: str, preserve_paths: list[str] | None = None, *, work_id=None) -> str:
    with workflow_admission(root, work_id or branch_work_id(root)):
        return _resume(root, coordinator_sha, preserve_paths, work_id or branch_work_id(root))


def _resume(root: Path, coordinator_sha: str, preserve_paths, work_id) -> str:
    porcelain = _run(root, ["git", "status", "--porcelain"]).stdout
    git_dir = Path(_run(root, ["git", "rev-parse", "--git-dir"]).stdout.strip())
    if not git_dir.is_absolute():
        git_dir = root / git_dir
    in_progress = (git_dir / "MERGE_HEAD").exists() or (git_dir / "CHERRY_PICK_HEAD").exists()
    if not porcelain.strip() and not in_progress:
        return "continue"
    anc = _run(root, ["git", "merge-base", "--is-ancestor", coordinator_sha, "HEAD"], check=False)
    if anc.returncode != 0:
        raise Escalate("cannot abort to coordinator_sha; not an ancestor of HEAD")
    validate_candidate(root, work_id, coordinator_sha)
    if preserve_paths:
        # Abort protocol work without letting a global reset rewind/remove the
        # tracked runtime state currently protected by the coordinator lock.
        # --quit clears operation metadata but leaves index/worktree intact.
        if (git_dir / 'MERGE_HEAD').exists():
            _run(root, ['git', 'merge', '--quit'])
        if (git_dir / 'CHERRY_PICK_HEAD').exists():
            _run(root, ['git', 'cherry-pick', '--quit'])
        current = _run(root, ['git', 'rev-parse', 'HEAD']).stdout.strip()
        # update-ref leaves even an unmerged index untouched; reset --soft
        # refuses that index. Expected-old guards against concurrent ref drift.
        _run(root, ['git', 'update-ref', '-m', 'ask resume source repair', 'HEAD', coordinator_sha, current])
        _run(root, ['git', 'restore', f'--source={coordinator_sha}', '--staged', '--worktree',
                    '--', '.', *preserve_paths])
        return 'aborted'
    if in_progress:
        _run(root, ["git", "merge", "--abort"], check=False)
        _run(root, ["git", "cherry-pick", "--abort"], check=False)
    _run(root, ["git", "reset", "--hard", coordinator_sha])
    return "aborted"
