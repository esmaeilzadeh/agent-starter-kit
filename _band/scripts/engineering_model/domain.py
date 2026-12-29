"""Pure semantic command boundary; filesystem publication belongs to actions."""
from .schema_ids import schema_matches
from copy import deepcopy
from datetime import datetime, timezone

from .validation import LIFECYCLES
from .identities import execution_identity


def task_states(document):
    nodes = {node["id"]: node for node in document.get("nodes", [])}
    dependencies = {}
    for edge in document.get("edges", []):
        if edge["type"] == "depends_on":
            dependencies.setdefault(edge["source"], []).append(edge["target"])
    result = []
    for identity, node in sorted(nodes.items()):
        if node["type"] != "task":
            continue
        blockers = []
        for target in sorted(dependencies.get(identity, [])):
            prerequisite = nodes[target]
            expected = {"decision": "resolved", "assumption": "confirmed", "task": "done"}[prerequisite["type"]]
            if prerequisite["lifecycle"] != expected:
                blockers.append({"id": target, "type": prerequisite["type"], "lifecycle": prerequisite["lifecycle"],
                                 "reason": f"{target} is {prerequisite['lifecycle']}; requires {expected}"})
        status = node["lifecycle"] if node["lifecycle"] in ("done", "retired") else "blocked" if blockers else "ready"
        item = {"id": identity, "lifecycle": node["lifecycle"], "status": status, "blockers": blockers}
        if schema_matches(document.get("schema"), 'band-engineering-model/v2'):
            from .identities import product_identity
            item["product_identity"] = product_identity(document["work_id"], identity)
            execution = execution_identity(node)
            item["execution_identity"] = ({"work_id": execution[0], "task_id": execution[1]}
                                           if execution is not None else None)
        result.append(item)
    return result


def _history(node, event, actor, reason, timestamp):
    node.setdefault("history", []).append({"event": event, "actor": actor, "rationale": reason,
                                          "timestamp": timestamp, "options": deepcopy(node["options"]),
                                          "resolution": deepcopy(node.get("resolution", {}))})


def _attribution(command):
    for name in ("actor", "rationale"):
        if not isinstance(command.get(name), str) or not command[name].strip():
            raise ValueError(f"{name} must be nonempty")
    return command["actor"], command["rationale"]


def _invalidate(document, roots, timestamp, actor, include_roots=False):
    nodes = {node["id"]: node for node in document["nodes"]}
    reverse = {}
    for edge in document["edges"]:
        if edge["type"] == "depends_on":
            reverse.setdefault(edge["target"], set()).add(edge["source"])
    pending = list(roots)
    seen = set(roots)
    affected = set(roots) if include_roots else set()
    while pending:
        for dependent in reverse.get(pending.pop(), ()):
            affected.add(dependent)
            if dependent not in seen:
                seen.add(dependent)
                pending.append(dependent)
    for identity in sorted(affected):
        node = nodes.get(identity)
        if node and node["type"] == "decision" and node["lifecycle"] == "resolved":
            _history(node, "invalidated", actor, "dependency changed: " + ", ".join(sorted(roots)), timestamp)
            node.pop("resolution", None)
            node["lifecycle"] = "open"


def apply_batch(document, commands, *, timestamp=None, changed_references=()):
    """Apply an isolated semantic proposal, with one revision for the whole batch."""
    candidate = deepcopy(document)
    effects = []
    timestamp = timestamp or datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    try:
        if not isinstance(commands, list):
            raise ValueError("commands must be an array")
        nodes = {node["id"]: node for node in candidate["nodes"]}
        for command in commands:
            if not isinstance(command, dict):
                raise ValueError("command must be an object")
            op = command.get("op")
            if op == "associate_subject":
                allowed = {"op", "subject", "revision", "snapshot_digest", "contribution",
                           "subject_snapshot_digest", "exclusions", "execution_owner", "actor", "rationale"}
                if set(command) != allowed:
                    raise ValueError("associate_subject requires a qualified subject, captured revision, bounded intent and attribution")
                actor, reason = _attribution(command)
                subject = command["subject"]
                if (not isinstance(subject, dict) or set(subject) != {"work_id", "node_id"}
                        or not isinstance(subject.get("work_id"), str) or not subject["work_id"]
                        or not isinstance(subject.get("node_id"), str) or not subject["node_id"]):
                    raise ValueError("associate_subject requires a qualified subject identity")
                # Foreign pointers are validated against their owning captured
                # model by the guarded action before this semantic batch.
                if subject["work_id"] == candidate.get("work_id") and subject["node_id"] not in nodes:
                    raise ValueError("associate_subject must select an existing node")
                if command.get("revision") != "snapshot" or not isinstance(command.get("snapshot_digest"), str):
                    raise ValueError("association must bind the captured model snapshot")
                subject_digest = command.get("subject_snapshot_digest")
                if (not isinstance(subject_digest, str) or len(subject_digest) != 64
                        or any(char not in "0123456789abcdef" for char in subject_digest)):
                    raise ValueError("association must bind the captured subject owner snapshot")
                if not isinstance(command.get("contribution"), str) or not command["contribution"].strip():
                    raise ValueError("association contribution must be nonempty")
                exclusions = command.get("exclusions")
                if not isinstance(exclusions, list) or any(not isinstance(item, str) or not item.strip() for item in exclusions):
                    raise ValueError("association exclusions must be nonempty strings")
                owner = command.get("execution_owner")
                if owner is not None and (not isinstance(owner, dict) or set(owner) != {"work_id", "task_id"}
                                          or any(not isinstance(v, str) or not v for v in owner.values())):
                    raise ValueError("execution_owner must be a qualified execution identity")
                if owner is not None and not any(execution_identity(node) == (owner["work_id"], owner["task_id"])
                                                 for node in nodes.values()):
                    raise ValueError("execution_owner must resolve through an explicit Task execution alias")
                prior = candidate.get("subject_association")
                if prior is not None and (not isinstance(prior, dict)
                                          or not isinstance(prior.get("history"), list)):
                    raise ValueError("prior subject association history must be an array")
                history = deepcopy(prior.get("history", [])) if isinstance(prior, dict) else []
                if any(not isinstance(event, dict)
                       or any(not isinstance(event.get(key), str) or not event[key].strip()
                              for key in ("actor", "rationale", "timestamp"))
                       for event in history):
                    raise ValueError("prior subject association history entries require actor, rationale and timestamp")
                history.append({"actor": actor, "rationale": reason, "timestamp": timestamp})
                candidate["subject_association"] = {
                    "subject": deepcopy(subject), "revision": "snapshot",
                    "snapshot_digest": command["snapshot_digest"],
                    "subject_snapshot_digest": subject_digest,
                    "contribution": command["contribution"].strip(),
                    "exclusions": deepcopy(exclusions), "execution_owner": deepcopy(owner),
                    "history": history,
                }
                effects.append({"op": op, "id": subject["node_id"]})
                continue
            if op == "add_node":
                node = command.get("node")
                if set(command) != {"op", "node"} or not isinstance(node, dict) or not isinstance(node.get("id"), str):
                    raise ValueError("add_node requires a node definition")
                if "retired_plan" in node:
                    raise ValueError("retired plan bindings are assigned by the guarded transition")
                if node["id"] in nodes:
                    raise ValueError("node ID already exists")
                if node.get("type") == "decision" and (node.get("lifecycle") != "open" or node.get("resolution") is not None or node.get("history")):
                    raise ValueError("new decisions must start open; resolve/retire through attributable operations")
                node = deepcopy(node)
                candidate["nodes"].append(node)
                nodes[node["id"]] = node
                effects.append({"op": op, "id": node["id"]})
                continue
            if op in ("add_edge", "remove_edge"):
                edge = command.get("edge")
                if set(command) != {"op", "edge"} or not isinstance(edge, dict) or set(edge) != {"type", "source", "target"}:
                    raise ValueError("edge command requires exactly type/source/target")
                if not all(isinstance(v, str) for v in edge.values()):
                    raise ValueError("edge fields must be strings")
                if op == "add_edge":
                    if edge in candidate["edges"]:
                        raise ValueError("edge already exists")
                    candidate["edges"].append(deepcopy(edge))
                else:
                    if edge not in candidate["edges"]:
                        raise ValueError("edge does not exist")
                    candidate["edges"].remove(edge)
                if edge["type"] == "depends_on":
                    _invalidate(candidate, {edge["source"]}, timestamp, "document-change", include_roots=True)
                effects.append({"op": op, "id": edge["source"]})
                continue
            identity = command.get("id")
            if not isinstance(identity, str) or identity not in nodes:
                raise ValueError("command must select an existing node ID")
            node = nodes[identity]
            if op in ("resolve_decision", "reopen_decision", "retire_decision"):
                allowed = {"op", "id", "actor", "rationale"} | ({"option_id"} if op == "resolve_decision" else set())
                if set(command) - allowed:
                    raise ValueError("unexpected decision command field")
                actor, reason = _attribution(command)
                if node["type"] != "decision" or node["lifecycle"] == "retired":
                    raise ValueError("decision command requires a nonretired decision")
                if op == "resolve_decision":
                    if node["lifecycle"] != "open":
                        raise ValueError("only an open decision can be resolved")
                    selected = command.get("option_id")
                    if not isinstance(selected, str) or selected not in {o["id"] for o in node["options"]}:
                        raise ValueError("option_id must select a declared alternative")
                    node["resolution"] = {"option_id": selected, "actor": actor, "rationale": reason, "timestamp": timestamp}
                    node["lifecycle"] = "resolved"
                    _history(node, "resolved", actor, reason, timestamp)
                else:
                    if op == "reopen_decision" and node["lifecycle"] != "resolved":
                        raise ValueError("only a resolved decision can be reopened")
                    _history(node, "reopened" if op == "reopen_decision" else "retired", actor, reason, timestamp)
                    node.pop("resolution", None)
                    node["lifecycle"] = "open" if op == "reopen_decision" else "retired"
            elif op == "revise_node":
                if set(command) - {"op", "id", "changes", "actor", "rationale"}:
                    raise ValueError("unexpected revision command field")
                changes = command.get("changes")
                if not isinstance(changes, dict) or not changes or set(changes) - {"title", "description", "reference", "lifecycle", "options"}:
                    raise ValueError("revision changes must use mutable definition fields; IDs and types are immutable")
                if node["lifecycle"] == "retired":
                    raise ValueError("retired definitions cannot be revised")
                if node["type"] == "decision":
                    if "lifecycle" in changes:
                        raise ValueError("decision lifecycle changes require attributable decision operations")
                    if "options" in changes:
                        if node["lifecycle"] != "open":
                            raise ValueError("options may change only on an open decision")
                        _history(node, "options_revised", command.get("actor", "document-change"),
                                 command.get("rationale", "alternatives revised"), timestamp)
                if "lifecycle" in changes:
                    value = changes["lifecycle"]
                    if not isinstance(value, str) or value not in LIFECYCLES[node["type"]]:
                        raise ValueError("invalid lifecycle transition")
                node.update(deepcopy(changes))
            else:
                raise ValueError(f"unsupported command: {op}")
            effects.append({"op": op, "id": identity})
            _invalidate(candidate, {identity}, timestamp, command.get("actor", "document-change"))
        changed_references = set(changed_references)
        if changed_references:
            affected_roots = {
                node["id"] for node in candidate["nodes"]
                if isinstance(node.get("reference"), dict)
                and node["reference"].get("path") in changed_references
            }
            if affected_roots:
                _invalidate(candidate, affected_roots, timestamp, "document-change", include_roots=True)
        candidate["revision"] += 1
        return {"valid": True, "model": candidate, "diagnostics": [], "effects": effects, "tasks": task_states(candidate)}
    except (ValueError, KeyError, TypeError) as exc:
        return {"valid": False, "model": deepcopy(document), "diagnostics": [
            {"code": "EM002_COMMAND", "path": "$.commands", "message": str(exc)}], "effects": []}
