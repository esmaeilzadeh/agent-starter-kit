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
