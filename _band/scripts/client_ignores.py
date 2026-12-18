"""Manage the Git ignore rules for a locally installed client runtime."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys


BEGIN = b"# BEGIN Karband local installation"
END = b"# END Karband local installation"
RUNTIME = (
    "/band", "/_band/", "/.agents/band/", "/.agents/skills/band-*/",
    "/.cursor/skills/band-*/", "/.cursor/agents/band-*.md",
    "/.claude/agents/band-*.md", "/.codex/agents/band-*.toml", "/.opencode/agents/band-*.md",
    "/.band.env", "/skills-lock.json",
    "/ai-agent-engineering-guide.md", "/ai-agent-starter-band-spec.md",
    "/work/**/*.log", "/work/*/traceability/runs/*/*.json",
    "!/work/*/traceability/runs/*/results.json",
    "/work/*/traceability/static-runs/*/*.json", "/work/*/traceability/executions.lock",
    "/work/*/inner-loop/state.lock",
)
STAGES = (
    "00-explore", "01-grill", "02-spec", "03-spec-challenge", "04-spec-change",
    "05-plan", "06-implement", "07-review", "08-refactor", "09-verify", "10-accept",
)
COMMANDS = tuple(f"/.cursor/commands/{name}.md" for name in (*STAGES, "off-path"))
SHARED = (
    "/.band.env.example", "/.band/README.md", "/.cursor/hooks.json",
    "/.cursor/hooks/README.md", "/.cursor/hooks/access-preflight.sh",
    "/.cursor/hooks/git-guardrails.sh", "/.cursor/rules/commit-step-discipline.mdc",
    "/.cursor/rules/humanizer-docs-specs.mdc", "/.cursor/rules/starter-band-bootstrap.mdc",
    "/.cursor/rules/workflow-guidance.mdc", "/.cursor/rules/workstream-scope.mdc",
    "/.cursor/rules/writing-for-agents-machine-docs.mdc",
)
LEGACY = {
    b"/ask", b"/band", b"/.ask.env", b"/.ask.env.example", b".ask.env",
    b"/_band/", b".band.env", b".band/tracker-context.md", b"/.band/tracker-context.md",
    b"/.codex/hooks.json",
    b".agents/skills/", b"/.agents/skills/", b".agents/skills", b"/.agents/skills",
    b".agents/skills/*", b"!.agents/skills/band-*/",
    b"# Installed Karband kit", b"# Setup wizard secrets",
    b"# Prepared skills; ASK band-* projections are committed",
    b"# Prepared Community Skills (regenerate via _band/skills/prepare-skills.sh)",
    b"# Setup wizard secrets and current-issue context",
    b"# Exact retained caches; check-clean validates ignored runtime bytes too.",
    b"work/*/inner-loop/state.json",
    b"work/*/inner-loop/results/*.json",
    b"work/*/inner-loop/evidence/verify-*/integration.json",
    b"work/*/traceability/executions.json",
    b"work/*/traceability/completion.json",
    b"work/*/traceability/static-*.json",
    b"work/*/traceability/model-state/",
    b"work/*/traceability/runs/*/results.json",
}
# Accept previous managed rules so upgrades can replace them safely.
RULES = {rule.encode() for rule in (*RUNTIME, *COMMANDS, *SHARED)} | LEGACY


def consumer_rules(data: bytes) -> bytes:
    """Remove only the kit's previous rules and its bounded managed block."""
    lines = data.splitlines(keepends=True)
    markers = [line.rstrip(b"\r\n") for line in lines]
    if BEGIN in markers or END in markers:
        if markers.count(BEGIN) != 1 or markers.count(END) != 1:
            raise ValueError("invalid Karband managed block in .gitignore")
        start, end = markers.index(BEGIN), markers.index(END)
        if start >= end or any(line not in RULES and not re.fullmatch(
                rb"/\.(?:agents|cursor)/skills/[A-Za-z0-9][A-Za-z0-9_-]*/", line)
                for line in markers[start + 1:end]):
            raise ValueError("unexpected content in Karband managed block in .gitignore")
        del lines[start:end + 1]
    return b"".join(line for line in lines if line.strip() not in LEGACY).rstrip(b"\r\n")


def stock_file(target: Path, source: Path, rule: str, owned: dict) -> bool:
    name = rule[1:]
    local, stock = target / name, source / name
    if not local.is_file():
        return False
    data = local.read_bytes()
    return ((stock.is_file() and data == stock.read_bytes())
            or owned.get(name, {}).get("sha256") == hashlib.sha256(data).hexdigest())


def installed_ownership(target: Path) -> dict:
    manifest = Path(subprocess.check_output(
        ["git", "rev-parse", "--path-format=absolute", "--git-path", "karband-transactions/owned-files.json"],
        cwd=target, text=True,
    ).strip())
    try:
        info = manifest.lstat()
    except FileNotFoundError:
        return {}
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise ValueError(f"unsafe installed-file ownership manifest: {manifest}")
    document = json.loads(manifest.read_bytes())
    if (not isinstance(document, dict) or document.get("schema") != "karband-installed-files/v1"
            or not isinstance(document.get("files"), dict)):
        raise ValueError(f"invalid installed-file ownership manifest: {manifest}")
    return document["files"]


def update(target: Path, source: Path) -> None:
    from distribution import DistributionError, read_manifest

    owned = installed_ownership(target)
    manifest = target / ".agents/band.local/skills/manifest.yaml"
    if not manifest.is_file():
        manifest = source / "_band/skills/manifest.yaml"
    try:
        entries = read_manifest(manifest) if manifest.is_file() else []
    except DistributionError:
        # Skip-prepare installs preserve client manifests; prepare validates them.
        entries = []
    prepared = tuple(f"/{directory}/{entry['skill']}/"
                     for entry in entries
                     for directory in (".agents/skills", ".cursor/skills"))
    rules = (*RUNTIME, *COMMANDS, *prepared,
             *(rule for rule in SHARED if stock_file(target, source, rule, owned)))
    if (target / '.band/binding.json').is_file():
        rules = (*(rule for rule in RUNTIME if rule.startswith(('/work/', '!/work/', '/.band.env', '/skills-lock.json'))), *prepared)
    path = target / ".gitignore"
    client = consumer_rules(path.read_bytes() if path.exists() else b"")
    block = b"\n".join((BEGIN, *(rule.encode() for rule in rules), END, b""))
    path.write_bytes((client + b"\n\n" if client else b"") + block)
    tracked = subprocess.check_output(
        ["git", "ls-files", "--cached", "--ignored", "-z", *(f"--exclude={rule}" for rule in rules)],
        cwd=target,
    )
    if tracked:
        count = len(tracked.split(b"\0")) - 1
        print(f"karband: {count} kit paths are still tracked. "
              "Review the Karband ignore block and remove those paths from the index with git rm --cached.",
              file=sys.stderr)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    try:
        update(args.target, args.source)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"karband: cannot update client ignore rules: {exc}")
