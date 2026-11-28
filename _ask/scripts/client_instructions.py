"""Install a mandatory workflow pointer for agents without startup hooks."""

from pathlib import Path


INSTRUCTION_FILES = ("AGENTS.md", "AGENTS.override.md", ".claude/rules/askit.md")
BEGIN = b"<!-- BEGIN AskIt workflow -->"
END = b"<!-- END AskIt workflow -->"
WORKFLOW = b"""## Required AskIt workflow

Before starting or resuming any repository task, read and follow
`.agents/ask/session.md` from the repository root. Use its request routing,
continuation checks, and applicable gates before editing files. If the workflow
file is missing, stop project work and report that the local AskIt installation
must be restored."""
BOOTSTRAP = b"\n".join((BEGIN, WORKFLOW, END, b""))
BOOTSTRAP_CRLF = BOOTSTRAP.replace(b"\n", b"\r\n")


def with_bootstrap(data: bytes) -> bytes:
    newline = b"\r\n" if b"\r\n" in data else b"\n"
    if BEGIN in data or END in data:
        if (data.count(BEGIN) != 1 or data.count(END) != 1
                or (BOOTSTRAP not in data and BOOTSTRAP_CRLF not in data)):
            raise ValueError("invalid AskIt workflow block in repository instructions")
        return data
    separator = (newline if data.endswith(newline) else newline * 2) if data else b""
    return data + separator + BOOTSTRAP.replace(b"\n", newline)


def install(root: Path) -> None:
    for name in INSTRUCTION_FILES:
        path = root / name
        if name == "AGENTS.override.md" and not path.exists():
            continue
        original = path.read_bytes() if path.exists() else b""
        updated = with_bootstrap(original)
        if updated != original:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(updated)
