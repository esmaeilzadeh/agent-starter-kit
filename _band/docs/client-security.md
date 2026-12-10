# Client acquisition and security

## Acquire and trust the client

On Debian and Ubuntu, obtain the `.deb` from the trusted Karband GitHub Release
and install it with `sudo apt install ./karband_<version>_amd64.deb`, substituting
the downloaded version (x86-64). APT manages the launcher and bundled runtime,
including its private Python interpreter. No system Python package is required.
The interpreter is a SHA-256-pinned [python-build-standalone installation](https://docs.astral.sh/python-build-standalone/distributions/),
kept outside the shared Git checkout in `/usr/lib/karband/python/`.
A sibling `python` symlink under the user data directory lets the user-local
launcher select it on every invocation. A missing interpreter stops the launcher
instead of falling back to the host Python. The
first invocation creates a user-owned independent Git checkout under
`${XDG_DATA_HOME:-~/.local/share}/karband/band/`. Client repositories receive only
explicit opt-in bindings; shared defaults and scripts stay outside them.
The package contains a runtime-only Git snapshot with no development history,
tests, or product specs. Its `release-source-commit` records the tagged source
revision; the snapshot commit verified during installation differs from it.
Trust the release asset before running its launcher.

For Git-based installations, use a reviewed full commit. Clone the repository,
check out the full commit SHA you reviewed through a trusted channel, and pass
that same SHA as both `--ref` and `--expected-commit` to `karband self-install`.
The installer fetches that revision again, checks the full commit and clean
working tree, then publishes the cache. A checksum printed by the same
unverified download is not an independent trust source. The first execution of
the reviewed `karband` file is still an explicit user trust decision.

The installed launcher records its accepted commit outside the project. If the
checkout is modified, or its revision differs from the recorded one, restore
your local edits before updating
from a reviewed full SHA using `karband update` with the same full-SHA arguments. The
previous cache is retained until the verified replacement is published. For
an existing consumer, install the desired package first, then run:

```sh
/usr/bin/karband update   # once after installing a newer package
karband upgrade          # migrate/refresh bindings in this project
```

The project upgrade uses the runtime alongside the local launcher and a write
transaction to preserve recoverable state. Run `/usr/bin/karband upgrade` for
the first migration of an older checkout. It selects the packaged launcher
even if a Git-installed launcher takes precedence on `PATH`.

## Session hooks

Commit the Karband startup instructions in `AGENTS.md`, an existing
`AGENTS.override.md`, and `.claude/rules/karband.md` after installing or upgrading.
They require the Karband workflow before starting or resuming repository work.
Codex and OpenCode read `AGENTS.md`. Codex uses `AGENTS.override.md` when present.
Cursor reads the root instructions and its always-applied rule. Claude Code
loads `.claude/rules/karband.md`. Each pointer requires `karband session`, which
loads external defaults plus `.agents/band.local/session.md`. A fresh clone needs
the shared installation on that machine, then a new agent session.

Fresh installs and supported upgrades register Karband in `.cursor/hooks.json`
(`sessionStart`) and `.codex/hooks.json` (`SessionStart`). Both load
the external `.agents/band/session.md` through `karband session` and report the access
preflight result. A blocked path produces a stop instruction. Cursor's
`starter-band-bootstrap.mdc` rule loads the same instructions when startup
context is unavailable.

These are local editor hooks. Codex project hooks depend on the runtime's trust
choice and supported hook execution. The commands require Git and the local shell; packaged installations supply Python.

The installer appends one managed block to each startup file and preserves
existing text, unrelated hook entries, and local editor settings. Invalid hook
configuration or a malformed managed block aborts the installation transaction.
Use the local packaged launcher for clients installed before the root
instruction migration. See [Codex integration](codex-integration.md#migrating-a-consumer-installed-before-repository-startup-instructions).

Repository instructions govern agents that load them. `./band` commands check
workflow gates, and Git or CI admission is separately configured by the project.

## Remove previously tracked band files

Run `karband upgrade --dry-run` first, then `karband upgrade`. Migration removes
only verified, unmodified band-owned files. Modified/unknown leftovers remain
on disk; project settings, policies and stage customizations are preserved in
`.agents/band.local/`. The upgrader does not stage changes or rewrite history.
Review `git status` and commit the intended removals and new portable bindings.
Clear any stale code index that previously included band implementation.

A system install alone binds no repository. To remove an opt-in, run
`karband unbind`; retain the project's customizations and engineering records.
Shared updates use an exclusive lock and refuse dirty/in-use installations;
restart existing agent sessions after updating. Installing an earlier reviewed
commit is the rollback path. Private verifier evidence snapshots may remain
under Git metadata to preserve accepted task evidence; no verifier runtime is
copied into the client working tree.

## Credentials

Review `.band.env` before migration. Run `./band credentials migrate`; it parses
assignments as data and never evaluates shell syntax. The supported
`TRACKER_TOKEN` alias maps to the configured GitHub or Jira credential and is
stored in a versioned private record. Only credential assignments are removed
from `.band.env`; comments and public tracker settings remain. Existing
conflicting private credentials stop migration before the legacy file is
changed. Old private files containing only `TRACKER_TOKEN` are unbound to a
tracker URL: migration and MCP launch stop without changing them. Re-enter the
tracker URL and token with `./band setup` to replace that file. The Git index and
history are never edited. If the old file was
tracked or staged, rotate the credential because its old value may remain in
history. See [issue tracker setup](agents/issue-tracker.md).

## Verification environment and logs

Verification commands inherit only a small base environment (`PATH`, home and
user identity, locale, timezone, and `TMPDIR`). A check or test runner can add
explicit `env_allow` names in `.agents/verification.yaml` or the test plan.
Names containing credentials, tokens, secrets, API keys, loader settings,
Python settings, or `BAND_` metadata are rejected; runner-owned metadata cannot
be overridden by an allowlisted value.

Raw logs and execution outputs are private: output directories use mode `0700`
and files use mode `0600`. Keep raw output out of source commits; commit useful
redacted summaries and review evidence with references or digests as needed.
If old traceability `.log` files are already tracked, ignore rules do not
untrack them; inspect and remove them from the repository in a reviewed
cleanup commit. Rotate any exposed credentials. This does not rewrite history.
Verification warns about tracked legacy logs.

## Local UI

`./band ui` binds to `127.0.0.1` by default. To expose it on another interface,
pass an explicit Streamlit address, for example `./band ui --server.address
0.0.0.0`. This is a deliberate network exposure choice; use the narrowest
address your workflow needs.

## Model decisions and existing records

Model selection is confirmed once during Grill as one complete role/stage
table. The user can accept the defaults or submit requested exceptions
together; stage transitions do not reopen routine model pickers. An explicitly
saved workstream choice takes precedence over ambient model environment
settings. See [Codex model routing](codex-model-routing.md) for this runtime's
defaults and overrides.

An existing workstream keeps its configured implementation model until an
authorized Grill or explicit user change records a new policy. Legacy records
reuse their configured choices; they are not treated as consent to a newer
"latest accessible" policy. At implementation entry, inspect the real
orchestrator identity. If the runtime cannot switch the current session and
verify the result, stop at the manual handoff and name the required model and
the runtime UI action. Do not infer a successful handoff from child-agent
startup flags or edited settings. For consequential uncertainty, investigate
missing facts, consult on technical judgment, and ask the human for preferences
or authority. Consultation cannot change scope, replace independent review, or
waive verification. See [uncertainty routing](../policies/workflow.md#model-confidence-escalation).
