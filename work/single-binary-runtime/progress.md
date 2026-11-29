# Implementation record

Route: feature. The human authorized continuation through implementation on
2026-11-28 and requested safe dogfooding where possible.

## Dogfooding

The recorded frozen checkout is clean at
`0e303265ceae1fbcdc9b2261bd922b003ab68924`, located at
`/home/mohamad/Projects/UNI/ai-agent-start-kit-dogfood-0e303265`.
Its dispatcher and workstream scripts derive the client root from their own
location; they cannot safely govern this separate product checkout. The kit
therefore remains disabled for this source implementation. Do not change the
pin during this task. The new shared-runtime support will allow later tasks to
use a separately installed reviewed revision against the source checkout.

## Scope

Implement shared dispatch and root separation, minimal per-repository bindings
and native adapters, safe legacy migration and lifecycle operations, packaging,
and documentation. Preserve project-owned configuration and recorded work.

## Shared dispatch and bindings

Implemented separate runtime/client roots, shared session and stage loading,
repository-only adapters, transactional installation/migration/unbinding, and
project-local session/stage/policy/skill/model customizations.

Checks: seven shared-runtime integration journeys pass (including two independent
clients, stale inherited roots, verification, hooks, legacy migration, unbinding,
and atomic failure); five access checks and five existing model-configuration
tests pass. Packaging, shared update locking, older installer fixtures, and
full-suite verification remain in progress.

## Lifecycle and customization refinements

The user clarified that defaults remain under the home-folder installation and
client skills/flows may append instructions, never replace shared skill bodies.
Configuration (including role/pool/stage model maps and verification settings)
may override defaults. Loader and adapter generation preserve that distinction.

Added shared read/update locking, dirty-checkout refusal, offline Git-bundle
package provisioning, source-project file preservation, and lifecycle integration
tests. These tests run against committed revisions and are the next validation
step. The native hook schemas were checked against the official Codex and Cursor
documentation linked in the integration guide; actual interactive editor use
remains a separate check.

The local OpenCode catalog lists the approved lightning-free model, but does not
list beam-free, deepseek-v4.1-flash-free, or nemotron-3.5-super-vl-free. The
independent Phase 0 model substitution is not applied: no silent replacements.

## Client behavior and regression coverage

The installed-runtime journeys cover a real client Python application: checks
pass for correct code and fail for an intentionally broken implementation. Two
clients keep separate role mappings, session/stage additions, and custom skills;
a local replacement of the shared stage path cannot shadow the shared body.
Linked worktrees resolve their own root. Source-project binding leaves product
scripts and native skill files unchanged. Engineering Model commands and
inner-loop state initialization use shared tools; accepted verifier bytes remain
private evidence under Git metadata, not a copied client runtime.

Updated old copied-runtime fixtures to exercise forwarding adapters. Targeted
credential, launcher/trust, public model-flow, distribution, verification,
transaction-failure/recovery, first-run, installation, stage parity, and workstream
smoke checks pass. A broad pre-update Python run was interrupted after finding
stale client-layout assertions; its generated browser artifacts were restored.
Required repository verification and a final E2E rerun follow from the committed
implementation.

The package lifecycle check reproduced and caught an update-lock handoff
deadlock. Closing the exclusive installer lock on return fixes it. The package
journey now provisions the independent Git checkout offline and the shared-update
journey passes dirty/in-use refusal without rewriting client files.

## Runtime-only release assets

The human confirmed the existing `.deb` is sufficient; a ZIP is unnecessary.
Each annotated release tag already triggers package CI. The builder now archives
the runtime allowlist into a fresh, single-commit Git repository before creating
the offline bundle. Neither excluded source files nor development history can
remain in bundled Git objects. The snapshot records the tagged source SHA in
`release-source-commit` and its version in `release-version`.

Package checks inspect Git object paths, exclude tests, product specs, benchmarks,
and source-only generated adapters, and retain production UI modules (including
the test-detail renderer). The offline journey binds a real Python application,
passes its checks, then rejects a deliberately broken implementation.

## Final regression repairs

Shell fixtures that copy tools into temporary repositories now clear inherited
runtime/client roots. Their positive and negative checks pass with deliberately
invalid outer roots. Session setup failures are checked in their emitted context.
Rendered stage model commands use `askit model decision`, including installations
whose home-folder path contains spaces.

A focused regression reproduced a migrated, retained delegation policy shadowing
the shared policy during historical verification. Historical bound revisions now
use the required shared policy plus their committed local additions; legacy
unbound revisions retain their existing behavior. The regression fails before
the repair and passes afterward.

The complete installed-client integration journey also reproduced a task-review
lookup still requiring a client-local delegation policy. Task review recording
and validation now use the shared policy digest and client additions. The
journey passes through Red/Green evidence, delegated review, Verify, integration,
and acceptance without a tracked kit runtime.

## Final validation

Final product commit: `1f4e1aa6e37bbc96b28d3808cce8585ef2e0aa3d`.

- All 11 shared-installation/client E2E journeys pass at that commit, including
  the offline runtime-only package, independent clients, update/rollback,
  append-only skill additions, source-project preservation and broken-code
  rejection.
- All 37 traceability cases pass on rerun (three cases skipped because Node.js
  22.18+ is unavailable), including the full installed-client integration journey.
- A complete required CheckPlan run at `cab68a68` executed all 44 check entries.
  It passed 41; the remaining entries were the consumer-overlay fixture, the
  mutable-pin refusal fixture, and the traceability group. Those failures were
  reproduced, repaired and their affected checks/groups rerun successfully.
  The original aggregate result remains a failed run; it is not relabeled green.
- That full run passed all 48 crash/recovery cases, 30 scheduler reliability
  cases, 13 task-milestone cases, seven hook journeys, five access checks, and
  the remaining shell checks. The separate transaction-failure/recovery suite
  also passes all ten cases.

The runtime change after the full CheckPlan run is limited to task review's
canonical shared-policy lookup. Its installed-client integration journey and
the entire traceability group pass after the repair. Fixture-only repairs also
check native forwarding stubs and prevent ambient older launchers from being
selected.

Native adapter metadata and actual startup-hook commands were exercised;
interactive Codex/Cursor/OpenCode/Claude sessions and live model spawning were
not. The earlier interrupted broad Python/browser discovery run is not green
evidence. Source dogfooding remains disabled with the existing frozen pin and
location unchanged. No release was published.

## Post-release Python runtime correction (2026-11-29)

The shared-installation release shipped as v2.1.1, but its Debian metadata
required Python 3.11 and failed configuration on Ubuntu 22.04 (Python 3.10).
The human clarified that client Python versions must not constrain AskIt.
Lowering the dependency was superseded before publication.

Debian packages now carry a SHA-256-pinned python-build-standalone 3.12.16
runtime, including upstream notices, at `/usr/lib/askit/python/`. Scripts and
Markdown defaults remain in the independent home-folder Git checkout. Its
sibling `python` symlink selects the private interpreter, including on direct
user-local launcher calls and updates. A missing interpreter fails closed.
Packages target amd64 and depend on native OS libraries, not a Python package.
Interpreter headers, build metadata, pip, and upstream tests are excluded.
CI builds on Ubuntu 22.04 and simulates APT dependency resolution.

Validation before the v2.1.2 release candidate:

- The host-Python-blocked package E2E fails on v2.1.1 and passes with the bundled
  interpreter. It covers offline provisioning, user-local launcher selection,
  update/pointer restoration, session/stage loading, binding/upgrade preservation,
  passing and broken client code, and missing-interpreter refusal.
- Both shared-installation tests pass; the updated package E2E passes again
  after adding upgrade, environment, and stage checks and fixing a test typo.
- All 18 launcher/shared-runtime/client-verification cases pass on system
  Python 3.10 and on the bundled Python 3.12. The public Red/review/Verify/result/
  acceptance journey also passes on Python 3.12.
- Pinned Git self-install regression passes. Each modified shell entry point
  passes its own Bash syntax check.

The obsolete `~/.local/bin/askit` symlink to `~/.cache/askit/kit/askit` was removed
at the human's request; cached sources and client data were retained. The
unconfigured system v2.1.1 package needs a privileged upgrade, and unattended
sudo is unavailable. APT simulation with `--fix-broken --no-remove` upgrades the unconfigured v2.1.1
package to v2.1.2 without removals or a Python dependency. A disposable-client
upgrade from the actual v2.1.1 package to v2.1.2 also passes with host Python
blocked, including paths with spaces and preserved instructions/customizations.
CI publication and downloaded-asset verification remain release steps. Interactive editor sessions and non-amd64 packages are untested.
Source dogfooding stays disabled; the frozen copy and pin are unchanged.

### Final interpreter selection correction

v2.1.2 passed both release workflows. A subsequent path check reproduced a
host-Python fallback when `XDG_DATA_HOME` ended with `/`: string comparison with
the normalized checkout path failed. Packaged checkout selection now uses its
committed `release-version` marker, so it also refuses a missing interpreter
pointer. The updated host-blocked package E2E passes with a trailing-slash data
directory and checks both missing-runtime and missing-pointer failures. This
small correction is released as v2.1.3; v2.1.2's tag remains unchanged.

## Missing AskIt guidance in client launchers (2026-11-29)

Route: bug fix. A client clone with no `askit` on `PATH` previously received
only the shell's `exec: askit: not found` error. The forwarding `ask` script now
prints the installation link and asks the user to rerun `./ask`, writes guidance
to stderr, and exits 127. With AskIt present, arguments and exit status continue
through `exec`; the script does not install anything automatically.

The transaction layer recognizes the exact original three-line forwarding
script so clones without local ownership records can upgrade it. Edited
launchers remain protected. The existing demo launcher was refreshed through a
transaction scoped to `ask`; other working files and its existing Git index
were verified unchanged. Both missing-install and installed session paths pass
in that real demo.

Before release, all 11 shared-runtime cases and all ten client write/recovery
cases pass, including missing-install guidance, argument/exit forwarding,
cloned old-wrapper upgrade, and edited-wrapper refusal. Package E2E now checks
the missing-install path in an isolated PATH and verifies client code through
`./ask` with host Python blocked. Source dogfooding remains disabled.
