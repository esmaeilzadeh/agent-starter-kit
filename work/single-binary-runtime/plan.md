# Shared AskIt Installation and Repository Bindings Plan

Status: shared-installation implementation complete; automated evidence and
native-runtime limitations recorded in [progress.md](progress.md).
Date: 2026-11-28
Route: feature; replaces the single-binary client runtime design.
Scope: one independent AskIt Git repository on the client system, containing
scripts and Markdown workflow/skills, with minimal bindings installed only into
repositories the user chooses.

## Goal and authorization

Install and maintain AskIt once outside client repositories. Each opted-in
repository requires its agents to load that shared installation through a
concise repository instruction and the smallest necessary native adapters.
Updating AskIt must not require copying its implementation or workflow into
every client repository.

The human's 2026-11-28 direction replaces the binary design with this shared
codebase model. Keep this workstream directory so existing references survive.
The human's continuation authorizes implementation in this repository and
supersedes the previous handoff-only endpoint. Preserve the shared-installation
scope and existing independent model choices.
Develop AskIt with the kit disabled unless deliberately using the separately
pinned frozen dogfood checkout.

## Decisions

- Keep one user-owned AskIt Git checkout outside all client repositories,
  containing both executable scripts and Markdown instructions/skills.
- Maintain its version and Git history independently from client Git history.
  All bound repositories use this installation; no per-project runtime copies.
- Install `askit` on PATH as the entry point to that checkout.
- Running `askit` in an unbound repository offers an explicit installation
  choice. Merely installing AskIt on the system activates no repository.
  Noninteractive calls must not silently opt a repository in.
- Install a mandatory, minimal workflow pointer per selected repository, plus
  native bindings where its agent runtime needs them. Use `AGENTS.md` (plural)
  and supported runtime-specific instruction files.
- Keep defaults under the home-folder installation; keep each repository's
  skill/stage customizations, session flows, policy additions, and role/model
  mappings under `.agents/ask.local/`. Skill/flow additions supplement shared instructions; configuration overrides
  take precedence over defaults and survive shared updates.
- Keep client settings and engineering state in the client repository. The
  shared checkout contains kit code, defaults, and protocol, never client work.
- Replace PyInstaller and the single-binary design with runtime/client path
  separation and repository bindings. Debian packages carry a private Python
  interpreter outside the Git checkout, so client system Python versions do
  not constrain AskIt. Native interpreter packaging is architecture-specific;
  the initial package targets Linux amd64.
- Preserve the previously approved free-model work as an independent phase.

## Implementation baseline and change surface

`askit` already keeps a reviewed runtime outside projects through its Git
self-install path, and packaged installs provide a local runtime. However,
`_ask/scripts/install-kit.sh` and `upgrade-kit.sh` still copy it into projects
using `client-runtime-paths.txt`. `ask` resolves its root from its own path.

`client_instructions.py` installs a required block pointing at the project's
`.agents/ask/session.md`. `client-hooks.py` and `session-start.py` load workflow
and run access checks from that project-local runtime. Sync commands generate
native agent and skill files containing kit instructions locally.

Implementation must reach these surfaces together:

- `askit`, `ask`, bootstrap, completion, release trust, and project trust.
- Install/upgrade, ownership manifests, configuration migration, client ignore
  rules, and transactional writes.
- Session/stage/policy references, startup hooks, generated agents, skills,
  commands, and their runtime bindings.
- Script root resolution, verification and isolated runners, workflow
  references, inner-loop execution, and optional UI launch paths.
- Installer, launcher, sync, hook, runtime configuration, and packaging tests;
  README, security, integration, and ownership documentation.

## Target architecture

### Shared installation

Default user installation layout:

```text
~/.local/bin/askit                 # launcher for the shared installation
~/.local/share/askit/kit/          # independent, user-owned Git checkout
  .git/
  askit
  ask
  _ask/                           # scripts, policies, templates, docs, etc.
  .agents/ask/                    # session, stages, bindings, verification
  .agents/skills/                 # kit skills where generated
```

Use the XDG data directory when configured. The installation is ordinary source
and Markdown, usable offline after dependencies and requested skills are
prepared. The launcher resolves its location; client commits must not contain
machine-specific absolute installation paths.

Preserve reviewed-commit verification for installation and updates. Reuse the
existing trust and transaction mechanisms, adapting their path and ownership
assumptions. Refuse to overwrite a dirty shared checkout or switch files beneath
an active AskIt execution. Client agents read workflow/skills and run documented
commands; kit repairs belong in the AskIt source repository.

### Minimal repository binding

Proposed client layout:

```text
AGENTS.md                         # concise mandatory AskIt instruction
.ask/binding.json                 # portable opt-in marker/schema, no kit code
.agents/ask.local/                # project settings and overrides
.agents/verification.yaml         # project CheckPlan, when present
.cursor/, .codex/, etc.           # only required native adapter stubs/config
specs/, work/                    # project engineering records
```

Proposed managed instruction body, excluding ownership delimiters:

> Before any repository work, run `askit session` and follow its required workflow; stop and report setup failure if the command fails.

`askit session` is a proposed new command. It checks repository opt-in, resolves
the shared installation, runs access checks against the client repository, and
supplies mandatory session instructions with explicit client/runtime roots and
readable external instruction paths. Missing workflow is a visible failure,
never permission to proceed without it.

Keep the instruction a single sentence where possible. Require the workflow
before project work, including continuation. Managed delimiters permit safe
replacement/removal while preserving human text. Respect instruction precedence,
including an existing `AGENTS.override.md`, and unrelated instructions.

The binding marker records explicit repository opt-in and its format version.
Do not add runtime pinning, a global project registry, or per-project runtime
copies to solve discovery. A fresh clone with tracked bindings still needs
AskIt installed on that machine; missing setup produces a diagnostic rather
than silently downloading or activating anything.

### Native agent adapters

- Codex: repository instructions and supported project-local hooks; minimal
  skill/agent forwarding stubs only where native discovery needs them.
- Cursor: a project-scoped mandatory rule and supported startup hook; minimal
  native forwarding definitions for commands and stage discovery.
- OpenCode and Claude Code: preserve existing integrations through their
  project instruction/agent mechanisms, forwarding to shared definitions.
- Never add a system-wide always-on rule or globally discoverable workflow
  skill that activates AskIt in repositories the user has not selected.
- Keep stage contracts, policies, and skill bodies in the shared checkout.
  Local stubs hold only native metadata and the reference needed to load them.
- Preserve unrelated rules, hooks, skills, agents, and user configuration.

Verify each runtime's supported external-file access, instruction precedence,
hook format, and stage discovery before implementing its adapter. A pointer
alone does not demonstrate that an agent loads the workflow: exercise actual
startup. Record unavailable native-runtime checks explicitly.

### Runtime and client roots

Every command distinguishes:

- `ASK_RUNTIME`: resolved shared checkout; kit code and default data.
- `ASK_ROOT`: selected client repository/worktree; settings, work, product
  files, verification plans, and generated evidence.

Derive roots at the trusted launcher boundary, validate the client and binding,
and pass them explicitly to children. Do not let stale inherited roots redirect
work to another project. Invocation from a client subdirectory still selects
that Git root. A linked worktree uses its own workspace and correct Git metadata.

Audit shell script-directory roots, Python `__file__` lookups, dynamic imports,
`sys.executable` re-invocations, and literal `./ask`, `_ask/`, and `.agents/ask/`
references. Load implementation/defaults from `ASK_RUNTIME`; resolve project
overlays and outputs from `ASK_ROOT`. Preserve validation and error handling.
Use absolute shared executable paths and explicit client working directories.
Provide shared tools to isolated verification with its existing execution and
isolation protections; do not copy the runtime back into the client.

`askit <command>` becomes the canonical client interface. Update generated
instructions accordingly. Preserve existing `./ask` callers with at most a thin
forwarding entry point, never another dispatcher or runtime. The optional UI
stays in the shared installation with its optional dependencies; binary-specific
exclusions no longer apply.

### Lifecycle and migration

1. System installation creates the shared Git checkout and PATH launcher from
   a reviewed revision. It changes no client repository.
2. Explicit repository installation transactionally adds the binding and
   necessary selected adapters. Repeating it is idempotent.
3. A shared update changes the installation once. Future sessions in every
   bound repo use it without a project upgrade or rewritten client files when
   the binding schema is unchanged. Long-running agent sessions restart/reload
   before using the new version.
4. Preserve `askit upgrade` as an explicit repository binding refresh/migration,
   distinct from shared-runtime updates. Report both versions; reject incompatible
   binding schemas with a repair instruction.
5. Migrate settings before removing legacy runtime copies. Remove only verified,
   unmodified kit-owned files. Preserve customized policies, settings, local
   rules, credentials, prepared non-kit skills, and product files. Report
   ambiguous/modified leftovers. Never stage deletions or rewrite client history
   automatically.
6. Support explicit unbinding: remove only managed pointers, the marker, and
   generated adapters; preserve human instructions and project records. Removing
   the shared installation leaves bound repositories reporting missing setup.

Adapt `.deb` packaging and the Git bootstrap to provision the same independent
Git-checkout model. Each release tag builds and tests the `.deb` in CI. Package
only runtime scripts, Markdown skills, defaults, and supporting files in a fresh
Git snapshot; exclude tests, product specs, and source development history.
Seed the installation offline from that snapshot and record its source SHA.
The human confirmed the existing `.deb` is sufficient; no ZIP is required.
Retain the existing supported platform/dependency boundary;
no PyInstaller artifacts, extraction cache, embedded interpreter, or new
architecture matrix is needed. Follow the source release procedure when
implementation is published to `main`.

## Work breakdown

### Phase 0: independent boundary/model work

The shared-installation implementation preserves the approved model choices.
Unavailable provider catalog entries prevent the independent free-model
substitution; see [progress.md](progress.md). No substitute models are selected
without the recorded authority.

- Revise the client boundary for an external installation: workflow/skill
  Markdown is readable and documented commands executable; implementation
  repairs belong in the AskIt source repository.
- Preserve the previously approved OpenCode mapping:
  - 00 Explore, 01 Grill, 02 Spec, 04 Spec Change, 10 Accept:
    `opencode/beam-free`.
  - 03 Spec Challenge, 05 Plan, 06 Implement, 08 Refactor, 09 Verify:
    `opencode/deepseek-v4.1-flash-free`.
  - 07 Review LOW/MEDIUM: `opencode/nemotron-3.5-lightning-free`;
    HIGH/CRITICAL: `opencode/nemotron-3.5-super-vl-free`.
  - Pools: cheap `opencode/nemotron-3.5-lightning-free`; diverse
    `opencode/nemotron-3.5-super-vl-free`.
  - Families: `beam`, `deepseek`, `nemotron`; implementation: `deepseek`.
- Check provider availability during implementation without silently substituting
  models. Update affected boundary/model fixtures together.

### Phase 1: root separation and shared execution

- Inventory root assumptions and callers; introduce separate roots using
  existing helpers where possible.
- Adapt dispatch, project trust, help/completion, and session startup to execute
  shared code against the selected client.
- Convert verification, workflow references, inner-loop children, sync/prepare,
  and optional UI paths. Keep source development working with the kit disabled.
- Verify representative client commands before stopping runtime copies in install.

### Phase 2: repository binding and native adapters

- Implement the marker, `askit session`, minimal managed instruction, and
  runtime-specific forwarding adapters.
- Adapt install, sync, ignore rules, ownership manifests, and transactional
  writes to the binding-only layout.
- Exercise startup and stage discovery in Codex and Cursor, then existing
  OpenCode/Claude integrations. Use an unbound repository as a control.

### Phase 3: lifecycle and legacy migration

- Provision the shared Git checkout through bootstrap and package paths;
  preserve reviewed-revision trust and offline execution.
- Separate shared updates from binding refresh. Protect in-use/modified shared
  checkouts and document rollback to a reviewed commit.
- Implement safe legacy migration and unbinding, preserving client data and
  unrelated agent configuration. Provide a dry-run migration report.

### Phase 4: validation and documentation

- Extend existing launcher/install/upgrade, hook, sync, runtime configuration,
  workflow-reference, and verification tests rather than adding a parallel harness.
- Update README, `_ask/docs/client-security.md`,
  `_ask/docs/codex-integration.md`, `_ask/OWNED-PATHS.md`, packaging checks,
  and generated help/examples.
- Explain opt-in, setup on another machine, shared updates affecting all bound
  repositories, restarting sessions, unbinding, legacy tracked files, and
  clearing stale client code indexes after migration.

## Acceptance criteria and evidence

- Fresh system installation creates one independent Git repo containing scripts
  and Markdown workflow/skills, and changes no client repository.
- Bind two unrelated projects. Both load the same shared revision; a third
  unbound repository receives no workflow or automatic installation.
- Bound trees contain only managed pointers/adapters, binding data, settings,
  and project work; no copied kit runtime or workflow bodies. Normal client
  source indexing does not ingest the external implementation.
- Actual supported agent sessions load external workflow before project work.
  Missing command, inaccessible instructions, incompatible schema, and failed
  client access checks produce clear stop diagnostics.
- Native stage/skill discovery works in Codex and Cursor through shared
  definitions; existing supported OpenCode/Claude integrations remain usable.
- Access checks, status, model, refs, verification/traceability, inner-loop
  children, preparation, hooks, and completion operate on the selected client.
  Cover subdirectories, spaces in paths, linked worktrees, and concurrent
  clients; no project state leaks into the kit or another client.
- Shared updates change the revision for both bound projects without changing
  client files when schemas are compatible. Reject modified/in-use checkouts;
  verify rollback to a reviewed revision.
- Legacy migration preserves customized/unrelated files, settings, secrets,
  and work; deletes only proven kit-owned copies; is repeatable and rolls back
  partial writes. Unbinding removes only AskIt-managed binding content.
- Shared commands work offline after setup. Existing source tests and targeted
  package/bootstrap checks pass; report unavailable native-agent checks honestly.

## Risks and implementation checks

- External-file access and discovery differ by runtime. Validate early; keep
  any required adapter minimal and project-scoped.
- A mandatory instruction is an agent workflow contract, not OS enforcement.
  Demonstrate loading; do not promise a text pointer forces every agent to obey.
- Shared updates affect every opted-in project. Preserve revision diagnostics,
  rollback, schema checks, and protection for active commands.
- Root confusion could write into the kit or another project. Cover target
  validation and subprocess/isolated-runner propagation.
- Legacy ownership can be ambiguous. Preserve modified files and report them;
  never delete a whole namespace solely because of its directory name.
- Linux remains the current platform boundary. This redesign does not itself
  add Windows support or change runtime/provider availability.

## Handoff

This replaces the single-binary plan in full. Implement root separation/shared
dispatch first, bindings/adapters second, migration/packaging third. Do not begin
by copying a new shared runtime into each project. This planning change contains
the implementation described above.
