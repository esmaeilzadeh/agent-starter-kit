from __future__ import annotations

import json
import copy
import os
import fcntl
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path


SCHEMA = "band-inner-loop-state/v1"


class ProtocolViolation(RuntimeError):
    pass


class CasConflict(RuntimeError):
    pass


class SecondWriter(RuntimeError):
    pass


@dataclass(frozen=True)
class ReconciliationAuthorization:
    allowed_source_paths: frozenset[str]
    adoption_context: object


def state_path(root: Path, work_id: str) -> Path:
    return root / "work" / work_id / "inner-loop" / "state.json"


def _require_coordinator() -> None:
    role = os.environ.get("BAND_INNER_LOOP_ROLE", "coordinator")
    if role == "worker":
        raise ProtocolViolation("worker must not write state.json (protocol violation)")


def _require_reconciled(root: Path, work_id: str, state: dict | None,
                        task_ids: list[str] | None = None,
                        allowed_source_paths: set[str] | None = None,
                        adoption_context=None) -> None:
    """Apply the recovery guard at every state mutation boundary."""
    from inner_loop.graph import load_graph
    from inner_loop.recovery import require_safe

    graph_path = root / "work" / work_id / "inner-loop" / "tasks.yaml"
    if graph_path.is_file():
        graph = load_graph(root, work_id)
    else:
        graph = {
            "work_id": work_id,
            "tasks": [{"id": task_id, "depends_on": [], "owned_paths": []}
                      for task_id in (task_ids or (state or {}).get("tasks", {}))],
        }
    require_safe(root, work_id, graph, state, allowed_source_paths=allowed_source_paths,
                 adoption_context=adoption_context)


def load_state(root: Path, work_id: str) -> dict:
    path = state_path(root, work_id)
    from inner_loop.checkpoint import CheckpointError, restore_cache
    from inner_loop.recovery import RecoveryRequired

    if not path.is_file():
        try:
            restored = restore_cache(root, work_id)
        except CheckpointError as exc:
            raise RecoveryRequired({
                "status": "recovery_required", "work_id": work_id,
                "evidence_paths": [str(path.relative_to(root))], "conflicts": [str(exc)],
            }) from exc
        if restored is None:
            raise FileNotFoundError(str(path))
        return restored
    raw = path.read_bytes()
    try:
        cached = json.loads(raw)
    except json.JSONDecodeError:
        # Preserve corrupt bytes for explicit reconciliation; they cannot be
        # proven to be an exact older generation.
        raise
    try:
        restored = restore_cache(root, work_id, cached)
    except CheckpointError as exc:
        raise RecoveryRequired({
            "status": "recovery_required", "work_id": work_id,
            "evidence_paths": [str(path.relative_to(root))], "conflicts": [str(exc)],
        }) from exc
    return restored if restored is not None else cached


@contextmanager
def state_lock(root: Path, work_id: str):
    """Serialize cooperative local processes; keep the lock inode across writes."""
    _require_coordinator()
    path = state_path(root, work_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def _write_state(path: Path, doc: dict) -> None:
    running = [tid for tid, t in doc["tasks"].items() if t.get("status") == "running"]
    if len(running) > 1:
        raise SecondWriter("second writer refused; running: " + ",".join(running))
    # Replacement is atomic for readers. File fsync is not a promise of power-loss
    # durability for the directory entry on every filesystem.
    name = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         prefix=".state-", suffix=".tmp", delete=False) as tmp:
            name = tmp.name
            tmp.write(json.dumps(doc, indent=2) + "\n")
            tmp.flush()
            os.fsync(tmp.fileno())
        os.replace(name, path)
    finally:
        if name is not None:
            Path(name).unlink(missing_ok=True)


def _publish_state(root: Path, work_id: str, doc: dict, *,
                   expected_head: str | None = None,
                   expected_branch: str | None = None) -> None:
    from inner_loop.checkpoint import is_repository, publish

    if is_repository(root):
        publish(root, work_id, doc, expected_head=expected_head,
                expected_branch=expected_branch)
    _write_state(state_path(root, work_id), doc)


def _preserve_attempt_history(before: dict, after: dict) -> None:
    """State transitions may append attempts but never rewrite archived ones."""
    old_tasks = before.get("tasks") or {}
    new_tasks = after.get("tasks") or {}
    for task_id, old_task in old_tasks.items():
        old_history = old_task.get("attempt_history") or []
        new_history = (new_tasks.get(task_id) or {}).get("attempt_history") or []
        if (not isinstance(old_history, list) or not isinstance(new_history, list)
                or len(new_history) < len(old_history)
                or new_history[:len(old_history)] != old_history):
            raise ProtocolViolation(
                f"task {task_id} attempt history cannot be removed or rewritten"
            )


def _preserve_existing_receipt(old, new) -> bool:
    """Allow receipt enrichment while preserving every previously recorded value."""
    if isinstance(old, dict):
        return isinstance(new, dict) and all(
            key in new and _preserve_existing_receipt(value, new[key])
            for key, value in old.items()
        )
    return old == new


def _preserve_attempt_evidence(before: dict, after: dict, *, archive: bool,
                               update_review: bool, finalize_verification: bool) -> None:
    """Prevent generic transitions from erasing completed execution milestones."""
    old_tasks = before.get("tasks") or {}
    new_tasks = after.get("tasks") or {}
    for task_id, old_task in old_tasks.items():
        new_task = new_tasks.get(task_id) or {}
        old_evidence = old_task.get("evidence") or {}
        new_evidence = new_task.get("evidence") or {}
        if archive and new_task.get("status") == "interrupted":
            old_history = old_task.get("attempt_history") or []
            new_history = new_task.get("attempt_history") or []
            if (len(new_history) == len(old_history) + 1
                    and new_history[:len(old_history)] == old_history
                    and new_history[-1].get("evidence") == old_evidence):
                continue
        old_runs = old_evidence.get("traceability_runs") or []
        new_runs = new_evidence.get("traceability_runs") or []
        if old_runs and (not isinstance(new_runs, list)
                         or new_runs[:len(old_runs)] != old_runs):
            raise ProtocolViolation(
                f"task {task_id} execution evidence cannot be removed or rewritten"
            )
        if "review" in old_evidence:
            if "review" not in new_evidence or (
                    not update_review and new_evidence["review"] != old_evidence["review"]):
                raise ProtocolViolation(
                    f"task {task_id} review evidence cannot be removed or rewritten"
                )
        for key, old_value in old_evidence.items():
            if key in {"traceability_runs", "review", "verification", "verification_record_digest"}:
                continue
            if new_evidence.get(key) != old_value:
                raise ProtocolViolation(
                    f"task {task_id} evidence field {key} cannot be removed or rewritten"
                )
        old_verification = old_evidence.get("verification") or {}
        if old_verification:
            new_verification = new_evidence.get("verification") or {}
            preserved = (
                _preserve_existing_receipt(old_verification, new_verification)
                if finalize_verification
                else new_verification == old_verification
            )
            if not preserved:
                raise ProtocolViolation(
                    f"task {task_id} verification receipt cannot be removed or rewritten"
                )
        if ("verification_record_digest" in old_evidence
                and not finalize_verification
                and new_evidence.get("verification_record_digest") !=
                old_evidence["verification_record_digest"]):
            raise ProtocolViolation(
                f"task {task_id} verification receipt digest cannot be removed or rewritten"
            )
        if old_task.get("status") == "integrated" and new_task.get("status") != "integrated":
            raise ProtocolViolation(f"task {task_id} integrated milestone cannot be rolled back")


def checkpoint_held_state(root: Path, work_id: str, doc: dict) -> dict:
    """Durably publish a transition while its state_transaction lock is held."""
    _require_coordinator()
    doc["revision"] = int(doc["revision"]) + 1
    from inner_loop.checkpoint import is_repository, publish
    if is_repository(root):
        publish(root, work_id, doc)
    return doc


@contextmanager
def state_transaction(root: Path, work_id: str, observed_revision: int | None = None,
                      *, archive_attempt_evidence: bool = False,
                      update_review: bool = False,
                      finalize_verification: bool = False,
                      reconciliation_validator=None):
    """Hold the lock through validation, side effects and one atomic state fold."""
    with state_lock(root, work_id):
        doc = load_state(root, work_id)
        stored = int(doc["revision"])
        before = copy.deepcopy(doc)
        if observed_revision is not None and stored != observed_revision:
            raise CasConflict(f"revision mismatch: observed={observed_revision} stored={stored}")
        authorization = (reconciliation_validator(doc)
                         if reconciliation_validator is not None else None)
        allowed_source_paths = (authorization.allowed_source_paths
                                if isinstance(authorization, ReconciliationAuthorization)
                                else authorization)
        adoption_context = (authorization.adoption_context
                            if isinstance(authorization, ReconciliationAuthorization) else None)
        _require_reconciled(root, work_id, doc,
                            allowed_source_paths=allowed_source_paths,
                            adoption_context=adoption_context)
        yield doc
        if reconciliation_validator is not None:
            if reconciliation_validator(before) != authorization:
                raise CasConflict("recovery adoption inputs changed during the state transaction")
        _preserve_attempt_history(before, doc)
        _preserve_attempt_evidence(before, doc, archive=archive_attempt_evidence,
                                   update_review=update_review,
                                   finalize_verification=finalize_verification)
        revision = int(doc["revision"])
        if revision < stored:
            raise CasConflict(f"transaction revision moved backwards: started={stored} current={revision}")
        doc["revision"] = revision + 1
        _publish_state(
            root, work_id, doc,
            expected_head=getattr(adoption_context, "source_head", None),
            expected_branch=getattr(adoption_context, "branch", None),
        )


def pending_task() -> dict:
    return {
        "status": "pending",
        "base_sha": "",
        "task_branch": "",
        "result_path": "",
        "boundary_reject": None,
        "review_round": 0,
        "debug_round": 0,
        "evidence": {},
        "attempt_number": 0,
        "attempt_id": "",
        "accepted_plan_ref": "",
        "accepted_plan_digest": "",
        "attempt_started_revision": None,
        "attempt_history": [],
    }


def require_unstarted_checkpoint(root: Path, work_id: str, task_ids) -> tuple:
    """Require exact retained state and pristine pending tasks under the state lock."""
    from inner_loop.checkpoint import read_checkpoint

    checkpoint = read_checkpoint(root, work_id)
    path = state_path(root, work_id)
    if checkpoint is None or path.is_symlink() or not path.is_file():
        raise ProtocolViolation("replacement requires the retained checkpoint and its exact state cache")
    state = checkpoint[1]
    if json.loads(path.read_bytes()) != state:
        raise ProtocolViolation("replacement requires state cache to match the retained checkpoint")
    if (set(state.get("tasks", {})) != set(task_ids)
            or any(task != pending_task() for task in state["tasks"].values())):
        raise ProtocolViolation("replacement requires an entirely unstarted task graph")
    return checkpoint


def cas_init(root: Path, work_id: str, task_ids: list[str], coordinator_sha: str = "") -> dict:
    _require_coordinator()
    doc = {
        "schema": SCHEMA,
        "work_id": work_id,
        "revision": 0,
        "coordinator_sha": coordinator_sha,
        "coordinator_branch": f"agent/{work_id}",
        "tasks": {
            tid: pending_task()
            for tid in task_ids
        },
    }
    path = state_path(root, work_id)
    with state_lock(root, work_id):
        if path.exists():
            try:
                doc = load_state(root, work_id)
            except json.JSONDecodeError:
                _require_reconciled(root, work_id, None, task_ids)
                raise
            # Existing state owns its task identities. Caller-supplied IDs are
            # only initialization input and must not make an idempotent retry
            # look like a conflicting graph when no accepted graph file exists.
            _require_reconciled(root, work_id, doc)
            return doc
        from inner_loop.checkpoint import CheckpointError, restore_cache
        try:
            restored = restore_cache(root, work_id)
        except CheckpointError as exc:
            from inner_loop.recovery import RecoveryRequired
            raise RecoveryRequired({
                "status": "recovery_required", "work_id": work_id,
                "evidence_paths": [str(path.relative_to(root))], "conflicts": [str(exc)],
            }) from exc
        if restored is not None:
            _require_reconciled(root, work_id, restored)
            return restored
        _require_reconciled(root, work_id, None, task_ids)
        _publish_state(root, work_id, doc)
        return doc


def cas_apply(root: Path, work_id: str, observed_revision: int, mutator) -> dict:
    with state_transaction(root, work_id, observed_revision) as doc:
        mutator(doc)
    return doc


def _require_reviewed_replacement(root: Path, work_id: str) -> None:
    if not (root / "work" / work_id / "plan-history").is_dir():
        return
    from verification.traceability.contracts import Invalid
    from verification.traceability.evidence import load_accepted, source_changes

    try:
        load_accepted(root, work_id, "HEAD", "HEAD")
        if source_changes(root, work_id):
            raise Invalid("replacement source has uncommitted changes")
    except Invalid as exc:
        raise ProtocolViolation(f"dispatch requires the committed reviewed replacement: {exc}") from exc


def spawn_writer(root: Path, work_id: str, task_id: str) -> dict:
    with state_transaction(root, work_id) as doc:
        running = [tid for tid, t in doc["tasks"].items() if t.get("status") == "running"]
        if running:
            raise SecondWriter(f"second writer refused; already running: {','.join(running)}")
        task = doc["tasks"][task_id]
        if task["status"] not in ("pending", "ready"):
            raise ProtocolViolation(f"cannot start {task_id}: {task['status']}")
        _require_reviewed_replacement(root, work_id)
        from inner_loop.attempts import new_attempt
        from inner_loop.local_verifier import pin_for_task
        pin_for_task(root, doc["coordinator_sha"])
        task.update(new_attempt(task_id, task, root, work_id, int(doc["revision"]) + 1))
        task["status"] = "running"
        task["base_sha"] = doc["coordinator_sha"]
    return doc
