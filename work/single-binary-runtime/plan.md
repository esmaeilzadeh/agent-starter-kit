# Single-Binary Client Runtime Plan

Status: approved for handoff. Implementation happens outside this repository.
Date: 2026-11-28
Scope: the AskIt runtime installed into client Git repositories. The AskIt
source repository keeps its `.py` and `.sh` files for development.

## Goal

Installed client repositories contain one executable for kit implementation
instead of Python and shell source files. Client agents must not discover kit
implementation by grepping `*.py` or `*.sh`, and `codebase-memory-mcp` must not
treat kit code as client code.

## Approved decisions

- Build one self-contained binary that embeds the existing runtime
  (PyInstaller one-file), extracted to a private cache.
- Support Linux amd64 and arm64.
- Exclude the optional Streamlit UI from the client binary.
- Distribute per-platform binaries as GitHub Release assets with a SHA-256
  manifest.
- Keep a minimal `askit` shell bootstrap for first install; every other command
  is handled by the binary.
- Keep source `.py` and `.sh` files in the AskIt repository; only installed
  client repositories get the binary.
- Phase 0 (client boundary and free-tier OpenCode models) remains approved and
  independent of the binary work.

## Current state

- 23 shell scripts (~1,965 lines): `_ask/scripts/*.sh` (20),
  `_ask/skills/prepare-skills.sh` (1), `.cursor/hooks/*.sh` (2).
- Python: 16 `_ask/scripts/*.py`, `_ask/scripts/engineering_model` (24 files),
  `_ask/scripts/inner_loop` (18 files), `.agents/ask/verification` (15 files),
  `.agents/ask/workflow_refs` (13 files); about 22k lines total.
- `ask` is a 346-line Bash dispatcher. `askit` is a 506-line Bash
  launcher/installer with an embedded Python trust-record block.
- `_ask/ui` is optional (Streamlit 1.59.2, watchfiles, Playwright, PyYAML).
- `.deb` is `Architecture: all` and depends on
  `bash, git, python3 (>= 3.11), rsync`.
- `_ask/scripts/client-runtime-paths.txt` installs `_ask/scripts`, `_ask/ui`,
  `.agents/ask`, and `ask`.
- `askit` trusts a release by verifying Git objects in a sparse checkout.
- `fcntl` makes Windows unsupported. `tiktoken` is used only by
  `.agents/ask/workflow_refs/benchmark.py`. PyYAML is optional in
  `_ask/scripts/engineering_model/canonical.py`.

## Target architecture

### Binary

- Entry point: `_ask/build/askit_entry.py`.
- PyInstaller spec: `_ask/build/askit.spec`.
- Build script: `_ask/build/build-binary.sh`.
- Pinned build requirements: `_ask/build/requirements-build.txt`.
- Embeds Python modules, shell scripts, protocol payload, completion text, and
  data files.
- Extracts shell/data payload to
  `$XDG_CACHE_HOME/askit/runtime/<version>-<build-id>/` with mode `0700`,
  atomic replace, a lock, and a hash manifest.
- The Python dispatcher sets:
  - `ASK_ROOT`: the client repository root.
  - `ASK_RUNTIME`: the extracted kit runtime root.
- Provides a `python3` shim in the cache so embedded shell scripts can keep
  calling `python3 script.py`. The shim invokes the binary's `_python` mode,
  which supports `-m`, `-c`, stdin, `sys.argv`, and `sys.path`.
- Handles `sys.executable` re-invocations: if the first argument is a `.py`
  path, dispatch to `_python`; otherwise use the normal CLI.

### Client install layout

```text
ask -> .ask/bin/askit        # tracked symlink
.ask/bin/askit               # binary, gitignored
.ask/runtime.json            # version, commit, hashes
_ask/                        # protocol, templates, docs, skills data only
.agents/ask/                 # stages, bindings, policies, data only
.agents/ask/verification/    # presets and .cjs runners only; no .py
.cursor/, .codex/, .claude/, .opencode/   # instructions; hooks call binary
```

No `_ask/scripts`, no `_ask/ui`, no `.agents/ask/verification/*.py`, no
`.agents/ask/workflow_refs/*.py`, and no kit `.sh` files in the client
repository.

### Bootstrap and trust

- Keep a minimal POSIX `askit` bootstrap at the repository root.
- It resolves `linux-amd64` or `linux-arm64`, downloads
  `askit-linux-<arch>` plus `SHA256SUMS` from the release, verifies the
  SHA-256, verifies the binary's embedded commit with
  `askit --version --json`, installs to
  `~/.cache/askit/bin/<version>/askit`, and links
  `~/.local/bin/askit`.
- Support `--binary <path>` for offline installs.
- Delegate all other commands to the binary.
- The `.deb` installs `/usr/bin/askit` directly and does not need the
  bootstrap.

### Release

- CI matrix builds amd64 and arm64.
- Publish `askit-linux-amd64`, `askit-linux-arm64`, `SHA256SUMS`,
  `release-manifest.json`, and per-architecture `.deb` packages.
- `.deb` changes: `Architecture: amd64|arm64`; `Depends: bash, git` (drop
  `python3` and `rsync` if `rsync` is ported).
- Trust chain: reviewed commit/release -> checksum manifest -> binary, with the
  embedded commit checked against the expected commit.
- Update `package-release.yml`, `pin-release.yml`,
  `.github/scripts/build-deb.sh`, `.github/scripts/test-deb.sh`, and the README
  install instructions.

## Work breakdown

### Phase 0: client boundary and free models (approved, independent)

- Bake the client-boundary rule into generated OpenCode agents and
  `AGENTS.md`: kit files under `_ask/` and `.agents/ask/` are protocol, not
  client implementation; do not search, summarize, or modify kit runtime.
- OpenCode model map:
  - `kit-00-explore`, `kit-01-grill`, `kit-02-spec`, `kit-04-spec-change`,
    `kit-10-accept`: `opencode/beam-free`.
  - `kit-03-spec-challenge`, `kit-05-plan`, `kit-06-implement`,
    `kit-08-refactor`, `kit-09-verify`:
    `opencode/deepseek-v4.1-flash-free`.
  - `kit-07-review` LOW/MEDIUM:
    `opencode/nemotron-3.5-lightning-free`; HIGH/CRITICAL:
    `opencode/nemotron-3.5-super-vl-free`.
  - Pools: cheap `opencode/nemotron-3.5-lightning-free`; diverse
    `opencode/nemotron-3.5-super-vl-free`.
  - Families: `beam`, `deepseek`, `nemotron`; implementation family:
    `deepseek`.
- Update `_ask/scripts/client_ignores.py`, `.agents/ask/session.md`, and the
  affected tests.

### Phase 1: single binary

1. Build scaffolding.
   - Add the entry point, spec, pinned build requirements, and build script.
   - Generate an embedded payload manifest from
     `client-runtime-paths.txt` minus code and UI.
   - Embed `release-version`, commit, and payload hashes.

2. Runtime path refactor.
   - Add a shared `runtime-env.sh`; replace
     `ROOT="$(cd "$(dirname "$0")/../.." && pwd)"` with `ASK_ROOT` and
     `ASK_RUNTIME`.
   - Replace kit-code paths under `$ROOT/_ask/scripts` and `$ROOT/.agents/ask`
     with `$ASK_RUNTIME` equivalents.
   - Audit all `sys.executable` re-invocations and
     `importlib.util.spec_from_file_location` uses.
   - Audit `__file__`-relative lookups in `engineering_model`, `verification`,
     and `workflow_refs`; route data lookups to `ASK_ROOT` or embedded data.
   - Exclude `workflow_refs/benchmark.py` and `tiktoken` from the client
     binary; document the benchmark as source-only.
   - Confirm the PyYAML fallback or bundle PyYAML.

3. Dispatcher.
   - Port `ask` routing, help, and completion to Python; preserve command
     names and aliases.
   - Implement `_python` compatibility mode and `--complete`.
   - Implement `ask ui` as an install hint because the UI is excluded.

4. Install and upgrade.
   - `askit install` writes the binary to `.ask/bin/askit`, creates the `ask`
     symlink, writes `.ask/runtime.json`, and copies the embedded protocol
     payload.
   - `askit upgrade` replaces kit-owned payload atomically, preserves consumer
     settings, removes legacy kit `.py` and `.sh` files, and updates
     `.gitignore`.
   - Update the semantics of `client-runtime-paths.txt` and `OWNED-PATHS.md`.
   - Replace or port `rsync` usage.

5. Hooks and instructions.
   - `.cursor/hooks.json` and `.codex/hooks.json` call the binary.
   - Remove `.cursor/hooks/*.sh` from the client install.
   - Update `_ask/scripts/client-hooks.py`,
     `_ask/scripts/client_instructions.py`, and workflow-block migration.

6. Packaging and release.
   - Build per-architecture binaries in CI; generate checksums and the release
     manifest.
   - Build per-architecture `.deb` packages; update tests and README.
   - Publish assets and update the pin workflow and bootstrap checksums.

7. Tests.
   - Binary smoke: `--version`, `--help`, `access-check`, `status`, `model`,
     `refs`, `verify`, `completion`, `install`, and `upgrade`.
   - Layout assertions: no kit `*.py` or `*.sh` in the client; `ask` is a
     symlink; `.ask/bin/askit` is the binary.
   - Upgrade fixture from the current source layout to the binary layout.
   - Checksum tamper rejection, cache permissions, and arm64 execution.
   - Hook startup, the existing Python test suite from source, and
     binary/source parity.

8. Documentation and migration.
   - Update README install/upgrade, `_ask/docs/client-security.md`,
     `_ask/docs/codex-integration.md`, and `_ask/OWNED-PATHS.md`.
   - Document migration for tracked kit files and stale
     `codebase-memory-mcp` indexes.

## Refactor inventory

- Dynamic imports:
  - `_ask/scripts/model-decisions.py`
  - `_ask/scripts/orchestrator-handoff.py`
  - `_ask/scripts/tracker-mcp.py`
- `sys.executable` re-invocations:
  - `_ask/scripts/sync-codex-skills.py`
  - `_ask/scripts/sync-runtime-agents.py`
  - `_ask/scripts/tracker-config.py`
  - `_ask/scripts/inner_loop/driver.py`
  - `_ask/scripts/inner_loop/evidence.py`
  - `_ask/scripts/engineering_model/benchmark.py`
  - `.agents/ask/verification/traceability/cli.py`
  - `.agents/ask/verification/traceability/adapters.py`
- `__file__`-relative path assumptions:
  - `_ask/scripts/model-decisions.py`
  - `_ask/scripts/sync-codex-skills.py`
  - `_ask/scripts/session-start.py`
  - `_ask/scripts/sync-runtime-agents.py`
  - `_ask/scripts/orchestrator-handoff.py`
  - `_ask/scripts/inner_loop/__main__.py`
  - `_ask/scripts/inner_loop/clean.py`
  - `_ask/scripts/intent-confirmation.py`
  - `_ask/scripts/engineering_model/projection.py`
  - `_ask/scripts/engineering_model/evidence.py`
  - `_ask/scripts/engineering_model/snapshot.py`
  - `_ask/scripts/engineering_model/canonical.py`
  - `_ask/scripts/engineering_model/benchmark.py`
  - `_ask/scripts/tracker-mcp.py`
  - `.agents/ask/verification/traceability/completion.py`
  - `.agents/ask/verification/traceability/adapters.py`
  - `.agents/ask/verification/traceability/service.py`
  - `.agents/ask/verification/run.py`
  - `.agents/ask/verification/plan.py`
- Optional or platform-specific dependencies:
  - `fcntl`: Linux only; acceptable for the approved platforms.
  - `tiktoken`: benchmark only; exclude from the client binary.
  - PyYAML: optional fallback in `engineering_model/canonical.py`.
  - Streamlit, watchfiles, Playwright, PyYAML: UI only; excluded.

## Acceptance criteria

- A fresh client install has no kit Python or shell source in the repository.
- `./ask` and `askit` work offline after install; hooks and completion work.
- `ask verify`, `ask status`, `ask model`, `ask refs`, and `ask install`/
  `upgrade` behave as before.
- `.deb` installs on amd64 and arm64; binary checksum and commit verification
  pass.
- Upgrading from the current install removes legacy kit code and preserves
  consumer files.
- OpenCode agents use the approved free models and carry the client-boundary
  rule.

## Risks and open points

- The path refactor is the largest risk. Mitigate with `ASK_ROOT`/
  `ASK_RUNTIME`, the `python3` shim, and binary/source parity tests.
- PyInstaller one-file extraction fails on a `noexec` `/tmp`. Validate on
  target distributions or use a compile-time runtime tmpdir under the user
  cache.
- Binary size and startup time; verify version and commit in addition to
  SHA-256.
- `tiktoken` benchmark and the Streamlit UI are excluded; document their
  source-only use.
- `ask` as a Git symlink requires `core.symlinks=true` (fine on Linux).
- Release trust mechanics need final confirmation: checksum manifest plus
  embedded commit verification, no signature.

## Handoff notes

- This plan covers the approved Phase 0 boundary/model work and the Phase 1
  single-binary runtime. Phase 0 can ship independently.
- Implementation is intentionally not part of this repository change; this
  commit stores the plan only.
- Source development continues to use the shell `ask` dispatcher and the
  Python sources. The binary is a release artifact for installed clients.
