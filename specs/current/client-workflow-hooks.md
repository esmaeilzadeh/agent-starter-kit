# Client workflow startup hooks

## Status

CURRENT

## Goal

Require the Karband workflow when an agent starts or resumes repository work, including when editor hooks are unavailable. Preserve the client's ownership of repository instructions.

## Acceptance criteria

- **CWH-001.** A fresh install creates trackable startup instructions for Codex, Cursor, OpenCode, and Claude Code. They require the shared workflow even when hooks are unavailable. Both session hooks load that workflow on successful access preflight and report a blocked path on failure.
- **CWH-002.** Repeated installs preserve client text in root instruction files and append at most one workflow block per file. Unrelated hook entries are preserved. Malformed managed blocks or hook configuration abort the installation transaction.
- **CWH-003.** The documented upgrade from an older release adds the startup instructions and registers both hooks. Existing client text and unrelated hooks are preserved.

## Constraints

Keep the workflow in band-owned files and commit the startup pointers in client repositories. Codex uses its runtime hook trust. The Karband source checkout keeps its self-development instructions. Git and CI admission are project-specific.

## E2E

Use disposable Git repositories to exercise fresh install, repeated install, and migration. Read the installed runtime configs and execute the registered commands against successful and failed access preflights. Use editor smoke checks where available. Dispose of fixture repositories afterward.

## Source intent

[Original session-hook intent](../../work/client-workflow-hooks/intent.md).
