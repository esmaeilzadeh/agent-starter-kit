"""Single-writer staged document actions and recoverable working-file projection.

The generation pointer is the authority, not independent working-file renames.
A durable journal permits forward recovery without executing an action twice.
Conflicting external writes are preserved and block admission.
"""
from .schema_ids import schema_matches
import base64
import ctypes
from contextlib import nullcontext
import hashlib
import json
import os
from pathlib import Path
import tempfile

from .admission import (_durable_write, _publish, _state_directory, _sync_directory,
                        _writer, load_published, validate_current)
from .snapshot import capture, is_current, read_input, safe_relative
from .domain import apply_batch
from .identities import execution_identity
from .passages import required_task_passages, selected_task_node


class Refused(ValueError):
    def __init__(self, code, message, path="$"):
        super().__init__(message)
        self.diagnostic = {"code": code, "message": message, "path": path}


def _encoded(raw):
    return base64.b64encode(raw).decode() if raw is not None else None


def _decoded(value):
    return base64.b64decode(value, validate=True) if value is not None else None


def _signature(status, raw):
    return {"status": status, "sha256": hashlib.sha256(raw).hexdigest() if raw is not None else None}


_UNSET = object()
_AT_FDCWD = -100
_RENAME_NOREPLACE = 1
_RENAME_EXCHANGE = 2


def _renameat2(source, target, flags):
    renameat2 = ctypes.CDLL(None, use_errno=True).renameat2
    renameat2.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    renameat2.restype = ctypes.c_int
    if renameat2(_AT_FDCWD, os.fsencode(source), _AT_FDCWD, os.fsencode(target), flags) != 0:
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code), str(target))


def _write_target(root, relative, raw, *, expected=_UNSET):
    if not safe_relative(relative):
        raise Refused("EM007_UNSAFE_CHANGE", "unsafe change path", relative)
    path = root / relative
    for parent in (path, *path.parents):
        if parent == root:
            break
        if parent.is_symlink():
            raise Refused("EM007_UNSAFE_CHANGE", "managed changes cannot replace symlink paths", relative)
    path.parent.mkdir(parents=True, exist_ok=True)
    if expected is _UNSET:
        status, expected = read_input(root, relative)
        if status not in {"present", "missing"}:
            raise Refused("EM007_RECOVERY_CONFLICT", "change target cannot be safely compared", relative)
    accepted = expected if isinstance(expected, tuple) else (expected,)
    replacement = raw if raw is not None else b""
    if path.exists() and (path.is_symlink() or not path.is_file()):
        raise Refused("EM007_UNSAFE_CHANGE", "managed target must be a regular file", relative)
    descriptor, staged = tempfile.mkstemp(prefix=".ask-document-", dir=path.parent)
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(replacement)
        stream.flush()
        os.fsync(stream.fileno())
    if not path.exists():
        if raw is None:
            Path(staged).unlink(missing_ok=True)
            return
        if None not in accepted:
            Path(staged).unlink(missing_ok=True)
            raise Refused("EM007_RECOVERY_CONFLICT", "change target disappeared before publication", relative)
        try:
            _renameat2(staged, path, _RENAME_NOREPLACE)
        except FileExistsError as exc:
            Path(staged).unlink(missing_ok=True)
            raise Refused("EM007_RECOVERY_CONFLICT", "external save appeared before publication", relative) from exc
    else:
        try:
            _renameat2(staged, path, _RENAME_EXCHANGE)
        except OSError as exc:
            Path(staged).unlink(missing_ok=True)
            raise Refused("EM007_RECOVERY_CONFLICT", "change target changed or cannot be atomically compared", relative) from exc
        displaced = Path(staged).read_bytes()
        if displaced not in accepted:
            try:
                if path.read_bytes() == replacement:
                    _renameat2(staged, path, _RENAME_EXCHANGE)
                    Path(staged).unlink(missing_ok=True)
                else:
                    raise OSError("destination changed again during conflict recovery")
            except OSError as exc:
                raise Refused("EM007_RECOVERY_CONFLICT",
                              f"external save preserved; displaced bytes retained at {staged}: {exc}", relative) from exc
            raise Refused("EM007_RECOVERY_CONFLICT", "external save raced with managed publication", relative)
        if raw is None:
            path.unlink()
        Path(staged).unlink(missing_ok=True)
    _sync_directory(path.parent)


def _clear_journal(state):
    (state / "pending.json").unlink()
    _sync_directory(state)


def _observe(root, snapshot, changes, candidate, additional_snapshots=()):
    observations = {path: _signature(snapshot.statuses[path], raw)
                    for path, raw in snapshot.files.items() if path not in changes}
    for path, raw in candidate.files.items():
        if path not in changes:
            observations[path] = _signature(candidate.statuses[path], raw)
    for external in additional_snapshots:
        for path, raw in external.files.items():
            if path not in changes:
                observations[path] = _signature(external.statuses[path], raw)
    return observations


def _observations_current(root, observations):
    return all(_signature(*read_input(root, path)) == signature
               for path, signature in observations.items())


def _rollback(root, journal):
    """Restore only our known bytes; never overwrite a conflicting external save."""
    conflicts = []
    for path, record in journal["changes"].items():
        status, current = read_input(root, path)
        before, after = _decoded(record["before"]), _decoded(record["after"])
        if current == after and status in ("present", "missing"):
            _write_target(root, path, before, expected=after)
        elif current != before or status not in ("present", "missing"):
            conflicts.append(path)
    return conflicts


def recover_locked(root, work_id, state, *, validated=None):
    """Resume a journal under the writer lock; no semantic action is re-invoked."""
    path = state / "pending.json"
    if not path.exists():
        return
    try:
        journal = json.loads(path.read_bytes())
        if not schema_matches(journal.get("schema"), 'band-document-transaction/v1') or journal.get("work_id") != work_id:
            raise ValueError("invalid document transaction journal")
        published = load_published(root, work_id)
        pointer = published.identity["digest"] if published is not None else None
        if pointer == journal["result_digest"]:
            _clear_journal(state)
            return
        if pointer != journal["base_generation"]:
            raise Refused("EM007_RECOVERY_CONFLICT", "published generation changed during interrupted action")
        if not _observations_current(root, journal["observations"]):
            conflicts = _rollback(root, journal)
            if not conflicts:
                _clear_journal(state)
            raise Refused("EM007_RECOVERY_CONFLICT", "external input changed during interrupted action")
        for relative, record in journal["changes"].items():
            status, raw = read_input(root, relative)
            before, after = _decoded(record["before"]), _decoded(record["after"])
            if status not in ("present", "missing") or raw not in (before, after):
                raise Refused("EM007_RECOVERY_CONFLICT", "external save conflicts with interrupted action", relative)
        for relative, record in journal["changes"].items():
            before, after = _decoded(record["before"]), _decoded(record["after"])
            _write_target(root, relative, _decoded(record["after"]),
                          expected=(before, after))
        if not _observations_current(root, journal["observations"]):
            conflicts = _rollback(root, journal)
            if not conflicts:
                _clear_journal(state)
            raise Refused("EM007_RECOVERY_CONFLICT",
                          "external input changed while managed recovery writes were applied")
        if validated is None:
            candidate, errors = validate_current(root, work_id, allow_pending=True)
        else:
            candidate, errors = validated, []
            if not is_current(candidate, root):
                errors = [{"code": "EM007_INPUT_CHANGED"}]
        if errors or candidate.identity["digest"] != journal["result_digest"]:
            conflicts = _rollback(root, journal)
            if not conflicts:
                _clear_journal(state)
            raise Refused("EM007_RECOVERY_CONFLICT", "interrupted candidate is no longer valid/current")
        if not _publish(state, candidate, root, guarded_base=journal["base_digest"],
                        guarded_observations=journal["observations"]):
            conflicts = _rollback(root, journal)
            if not conflicts:
                _clear_journal(state)
            raise Refused("EM007_RECOVERY_CONFLICT", "inputs changed during recovery publication")
        _clear_journal(state)
    except (KeyError, TypeError, UnicodeError, ValueError) as exc:
        if isinstance(exc, Refused):
            raise
        raise Refused("EM007_RECOVERY_CONFLICT", str(exc)) from exc


def run_action(root, work_id, expected, action, *, selected_task_id=None, selected_execution=None,
               precondition=None, additional_snapshots=None, selected_context_document=None):
    """Call action once on validated captured bytes; publish only its valid result.

    action returns a map of repository-relative document paths to bytes (or None
    for deletion). It must stage proposals, not mutate repository files itself.
    """
    root = Path(root).resolve()
    steps, base, candidate = [], None, None
    diagnostics = []
    try:
        state = _state_directory(root, work_id)
        with _writer(state):
            recover_locked(root, work_id, state)
            steps.append("pre")
            base, diagnostics = validate_current(root, work_id)
            if diagnostics:
                return _result(base, None, diagnostics, steps)
            if base.identity["digest"] != expected:
                raise Refused("EM007_STALE_INPUT", "displayed input snapshot is no longer current")
            if precondition is not None:
                precondition(base)
            context_snapshot = base
            if selected_context_document is not None:
                if not isinstance(selected_context_document, dict):
                    raise Refused("EM015_TASK_ID", "selected context document must be a validated model object")
                context_bytes = json.dumps(selected_context_document, ensure_ascii=False,
                                           sort_keys=True, indent=2).encode("utf-8")
                context_snapshot = capture(root, work_id,
                                           overrides={base.model_path: context_bytes})
                context_errors = context_snapshot.diagnostics(root)
                if context_errors:
                    first = context_errors[0]
                    raise Refused(first["code"], first["message"], first.get("path", "$"))
            try:
                selected = selected_task_node(context_snapshot, selected_task_id=selected_task_id,
                                              selected_execution=selected_execution)
            except ValueError as exc:
                raise Refused("EM015_TASK_ID", str(exc)) from exc
            if selected is not None:
                missing = required_task_passages(context_snapshot, selected["id"])
                if missing:
                    raise Refused("EM015_CONTEXT_REQUIRED",
                                  "selected Task requires unique captured spec and plan passages: "
                                  + ", ".join(missing), context_snapshot.model_path)
            external_snapshots = additional_snapshots() if callable(additional_snapshots) else ()
            for external in external_snapshots:
                if not is_current(external, root):
                    raise Refused("EM007_INPUT_CHANGED", "an external subject input changed before the action")
            published = load_published(root, work_id)
            generation = published.identity["digest"] if published is not None else None
            steps.append("action")
            changes = action(base)
            if not isinstance(changes, dict) or not changes:
                raise Refused("EM002_ACTION", "action must propose a nonempty document change batch")
            originals = {}
            for path, raw in changes.items():
                if not safe_relative(path) or (raw is not None and not isinstance(raw, bytes)):
                    raise Refused("EM002_ACTION", "changes require safe relative paths and byte payloads")
                status, original = read_input(root, path)
                if status not in ("present", "missing"):
                    raise Refused("EM007_UNSAFE_CHANGE", "change target cannot be safely read", path)
                originals[path] = original
            steps.append("post")
            candidate = capture(root, work_id, overrides=changes)
            diagnostics = candidate.diagnostics(root)
            if diagnostics:
                return _result(base, candidate, diagnostics, steps)
            if any(path not in base.files and path not in candidate.files for path in changes):
                raise Refused("EM002_ACTION", "change is outside the definition/reference closure")
            observations = _observe(root, base, changes, candidate, external_snapshots)
            if not is_current(base, root) or not _observations_current(root, observations):
                raise Refused("EM007_INPUT_CHANGED", "inputs changed while the action was staged")
            journal = {
                "schema": "band-document-transaction/v1", "work_id": work_id,
                "base_generation": generation, "base_digest": base.identity["digest"],
                "result_digest": candidate.identity["digest"], "observations": observations,
                "changes": {path: {"before": _encoded(originals[path]), "after": _encoded(raw)}
                            for path, raw in changes.items()},
            }
            _durable_write(state / "pending.json", json.dumps(journal, sort_keys=True).encode())
            _sync_directory(state)
            # Recovery applies the staged bytes, validates again, and moves the
            # single publication pointer. It never calls action again.
            recover_locked(root, work_id, state, validated=candidate)
            steps.append("publication")
    except Refused as exc:
        diagnostics = [exc.diagnostic]
    except (OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        diagnostics = [{"code": "EM002_ACTION", "path": "$", "message": str(exc)}]
    return _result(base, candidate, diagnostics, steps)


def _result(base, candidate, diagnostics, steps):
    return {"schema": "band-engineering-action/v1", "valid": not diagnostics,
            "diagnostics": diagnostics, "steps": steps,
            "validation_counts": {"pre": steps.count("pre"), "post": steps.count("post")},
            "input_snapshot": base.identity if base is not None else None,
            "snapshot": candidate.identity if candidate is not None else None}


def edit(root, work_id, expected, proposal, *, selected_task_id=None, selected_execution=None,
         replace_plan=False):
    """Guard a semantic batch plus coordinated canonical document changes.

    A callable proposal loader is opened only after pre-validation, so even
    parsing/action invocation cannot precede admission.
    """
    def action(snapshot):
        batch = proposal() if callable(proposal) else proposal
        if not isinstance(batch, dict) or set(batch) - {"commands", "files"}:
            raise Refused("EM002_ACTION", "batch supports only commands and files")
        files, commands = batch.get("files", {}), batch.get("commands", [])
        if any(isinstance(command, dict) and command.get("op") == "associate_subject"
               for command in commands):
            raise Refused("EM018_ASSOCIATION_ENTRY", "subject associations must use the guarded associate_subject entry")
        if not isinstance(files, dict) or (not files and not commands):
            raise Refused("EM002_ACTION", "batch must contain semantic commands or document changes")
        allowed = {f"specs/current/{work_id}.json", f"specs/current/{work_id}.md", f"work/{work_id}/test-plan.json"}
        if replace_plan:
            allowed.add(f"work/{work_id}/inner-loop/tasks.yaml")
            if set(files) != allowed or any(not isinstance(raw, str) for raw in files.values()):
                raise Refused("EM021_PLAN_REPLACEMENT", "provide the complete replacement spec, plan, and TaskGraph")
        if not set(files) <= allowed:
            raise Refused("EM002_ACTION", "file changes must target the selected workstream's canonical documents")
        changes = {}
        for path, text in files.items():
            if text is not None and not isinstance(text, str):
                raise Refused("EM002_ACTION", "file payload must be text or null", path)
            changes[path] = text.encode("utf-8") if text is not None else None
        changed_references = {
            path for path, payload in changes.items()
            if snapshot.files.get(path) != payload
        }
        result = apply_batch(snapshot.document, commands, changed_references=changed_references)
        if not result["valid"]:
            diagnostic = result["diagnostics"][0]
            raise Refused(diagnostic["code"], diagnostic["message"], diagnostic["path"])
        if replace_plan:
            _archive_retired_plan(Path(root), snapshot, result["model"], changes)
        changes[snapshot.model_path] = json.dumps(result["model"], ensure_ascii=False, sort_keys=True, indent=2).encode() + b"\n"
        return changes
    lock = nullcontext()
    if replace_plan:
        from inner_loop.state import state_lock
        from .validation import SLUG

        if not isinstance(work_id, str) or not SLUG.fullmatch(work_id):
            return _result(None, None, [Refused("EM007_WORK_ID", "invalid workstream ID").diagnostic], [])
        lock = state_lock(Path(root), work_id)
    try:
        with lock:
            return run_action(root, work_id, expected, action, selected_task_id=selected_task_id,
                              selected_execution=selected_execution)
    except (OSError, RuntimeError) as exc:
        if not replace_plan:
            raise
        return _result(None, None, [Refused("EM021_PLAN_REPLACEMENT", str(exc)).diagnostic], [])


def _archive_retired_plan(root, snapshot, model, changes):
    from inner_loop.graph import validate_graph
    from inner_loop.state import require_unstarted_checkpoint
    from inner_loop.yaml_lite import parse_yaml
    from verification.traceability.contracts import digest
    from verification.traceability.coverage import validate_plan
    from verification.traceability.evidence import contract_paths, load_accepted
    from .flows import archived_paths
    from .snapshot import decode
    from .validation import SCHEMA_V2

    work_id = snapshot.work_id
    if not schema_matches(model.get("schema"), SCHEMA_V2):
        raise Refused("EM021_PLAN_REPLACEMENT", "plan replacement requires a v2 Engineering Model")
    published = load_published(root, work_id)
    if published is None or published.identity != snapshot.identity:
        raise Refused("EM021_PLAN_REPLACEMENT", "admit the exact predecessor model before replacing its plan")
    spec_path, plan_path, graph_path = contract_paths(work_id)
    markdown_path = f"specs/current/{work_id}.md"
    old = load_accepted(root, work_id, "HEAD")
    new_graph = parse_yaml(changes[graph_path].decode())
    new_plan, new_spec = decode(changes[plan_path]), decode(changes[spec_path])
    violations = validate_plan(new_spec, new_plan, new_graph)
    graph_status = validate_graph(new_graph)
    if violations or graph_status != "ok":
        raise Refused("EM021_PLAN_REPLACEMENT", f"invalid replacement plan or TaskGraph: {graph_status}, {violations}")
    graph = parse_yaml(snapshot.files[graph_path].decode())
    if (any(digest(snapshot.documents.get(path)) != old["pin"][key + "_digest"]
            for key, path in (("plan", plan_path), ("spec", spec_path)))
            or digest(graph) != old["pin"]["graph_digest"]):
        raise Refused("EM021_PLAN_REPLACEMENT", "working contracts must match the current accepted plan")
    require_unstarted_checkpoint(root, work_id, (task["id"] for task in graph["tasks"]))
    old_digest = old["pin"]["plan_digest"]
    archive_spec, archive_plan = archived_paths(work_id, old_digest)
    archive_markdown = str(Path(archive_spec).with_suffix(".md"))
    for path, original in ((archive_spec, spec_path), (archive_plan, plan_path),
                           (archive_markdown, markdown_path)):
        raw = snapshot.files.get(original)
        status, existing = read_input(root, path)
        if raw is None or (status, existing) not in {("missing", None), ("present", raw)}:
            raise Refused("EM021_PLAN_REPLACEMENT", "historical contract conflicts or is unavailable", path)
        changes[path] = raw
    after = {node["id"]: node for node in model["nodes"]}
    new_task_ids = {task["id"] for task in new_graph["tasks"]}
    for before in snapshot.document["nodes"]:
        selected = after[before["id"]]
        execution = execution_identity(before)
        if (execution and execution[0] == work_id and execution[1] not in new_task_ids
                and selected != dict(before, lifecycle="retired")):
            raise Refused("EM021_PLAN_REPLACEMENT", "preserve and retire the superseded Task definition", before["id"])
        ref = before.get("reference") or {}
        if (before.get("retired_plan") is None and before["type"] in {"requirement", "scenario", "test"}
                and ref.get("path") in {spec_path, plan_path}):
            if selected != dict(before, lifecycle="retired"):
                raise Refused("EM021_PLAN_REPLACEMENT", "preserve and retire the prior local definition", before["id"])
            selected["retired_plan"] = old_digest


def associate_subject(root, work_id, expected, *, subject, contribution, exclusions,
                      execution_owner=None, actor, rationale, required_roles=()):
    """Record an explicit subject association through the common action guard.

    Required roles are resolved from the selected subject's captured context
    records before the semantic action runs; optional context remains optional.
    """
    from .domain import apply_batch

    required_roles = tuple(required_roles)
    subject_snapshot = None

    def precondition(snapshot):
        nonlocal subject_snapshot
        if not schema_matches(snapshot.document.get("schema"), 'band-engineering-model/v2'):
            raise Refused("EM018_ASSOCIATION_SCHEMA", "subject associations require a v2 Engineering Model")
        if (not isinstance(subject, dict) or set(subject) != {"work_id", "node_id"}
                or not isinstance(subject.get("work_id"), str) or not subject["work_id"]
                or not isinstance(subject.get("node_id"), str) or not subject["node_id"]):
            raise Refused("EM018_SUBJECT_ID", "subject must be a qualified work and node identity")
        if subject["work_id"] == work_id:
            subject_snapshot = snapshot
        else:
            from .validation import SLUG
            if not SLUG.fullmatch(subject["work_id"]):
                raise Refused("EM018_SUBJECT_ID", "foreign subject owner must be a work ID")
            subject_snapshot = capture(root, subject["work_id"])
            foreign_errors = subject_snapshot.diagnostics(root)
            if foreign_errors:
                raise Refused("EM018_SUBJECT_UNAVAILABLE", "foreign subject owner is not valid/current",
                              subject_snapshot.model_path)
        subject_document = subject_snapshot.document
        node_ids = {node.get("id") for node in subject_document.get("nodes", []) if isinstance(node, dict)}
        if subject.get("node_id") not in node_ids:
            raise Refused("EM018_SUBJECT_MISSING", "associated subject does not exist in its captured owning model")
        prior = snapshot.document.get("subject_association")
        if prior is not None:
            history = prior.get("history") if isinstance(prior, dict) else None
            if not isinstance(history, list):
                raise Refused("EM018_ASSOCIATION_HISTORY", "prior association history must be an array")
            if any(not isinstance(event, dict)
                   or any(not isinstance(event.get(key), str) or not event[key].strip()
                          for key in ("actor", "rationale", "timestamp"))
                   for event in history):
                raise Refused("EM018_ASSOCIATION_HISTORY", "prior association history entries require actor, rationale and timestamp")
        if not isinstance(contribution, str) or not contribution.strip():
            raise Refused("EM018_CONTRIBUTION", "association contribution must be nonempty")
        if (not isinstance(exclusions, list)
                or any(not isinstance(item, str) or not item.strip() for item in exclusions)):
            raise Refused("EM018_EXCLUSIONS", "association exclusions must be an array of nonempty strings")
        if not isinstance(actor, str) or not actor.strip() or not isinstance(rationale, str) or not rationale.strip():
            raise Refused("EM018_ATTRIBUTION", "association requires actor and rationale")
        if execution_owner is not None:
            if (not isinstance(execution_owner, dict) or set(execution_owner) != {"work_id", "task_id"}
                    or any(not isinstance(value, str) or not value for value in execution_owner.values())):
                raise Refused("EM018_OWNER_ID", "execution owner must be a qualified identity")
            identity = (execution_owner["work_id"], execution_owner["task_id"])
            if not any(execution_identity(node) == identity for node in snapshot.document.get("nodes", [])
                       if isinstance(node, dict)):
                raise Refused("EM018_OWNER_UNRESOLVED", "execution owner must resolve by an explicit Task alias")
        for role in required_roles:
            matches = [passage for passage in subject_snapshot.passages.values()
                       if passage.get("node_id") == subject["node_id"] and passage.get("role") == role]
            if (len(matches) != 1
                    or matches[0].get("resolution", {}).get("state") != "available"):
                raise Refused("EM018_CONTEXT_REQUIRED",
                              f"required {role} contribution context must resolve uniquely", snapshot.model_path)

    def action(snapshot):
        command = {"op": "associate_subject", "subject": subject, "revision": "snapshot",
                   "snapshot_digest": snapshot.identity["digest"], "contribution": contribution,
                   "subject_snapshot_digest": subject_snapshot.identity["digest"],
                   "exclusions": exclusions, "execution_owner": execution_owner,
                   "actor": actor, "rationale": rationale}
        result = apply_batch(snapshot.document, [command])
        if not result["valid"]:
            diagnostic = result["diagnostics"][0]
            raise Refused(diagnostic["code"], diagnostic["message"], diagnostic["path"])
        return {snapshot.model_path: json.dumps(result["model"], ensure_ascii=False,
                                                 sort_keys=True, indent=2).encode() + b"\n"}

    return run_action(root, work_id, expected, action, precondition=precondition,
                      additional_snapshots=lambda: [subject_snapshot] if subject_snapshot is not None else [])
