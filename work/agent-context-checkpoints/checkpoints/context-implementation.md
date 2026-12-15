# AGC-CHECKPOINT implementation checkpoint

Status: running. Task: AGC-CHECKPOINT. Workstream: agent-context-checkpoints.
Updated: 2026-12-15 20:48 UTC (cooperative update).

## Scope and authority

Implement the pinned AGC-CHECKPOINT outcome on `agent/agent-context-checkpoints`.
The accepted spec, seven named cases, and owned paths are pinned by the current
workstream entry. This note records operational state; it grants no approval or
verification authority.

## Current state

- TaskGraph revision 2: AGC-CHECKPOINT running; AGC-MODELS pending.
- Starting source: `78fa728f`.
- Test commit `57db2fe9` first had a setup-error run; `86c7bed9` corrected the
  fixture package path and produced assertion Red run `f37873b4` for all seven
  cases. Both runs are retained; the assertion run is checkpointed publicly.
- Follow-up fixture corrections add the scripts import path, optional policy copy,
  and ignored verification counter. Fixture-only commit `1969d254` produced a
  second, valid assertion Red through installed `askit`: run
  `8878b154567f4e8f8f95dd06ee336946`, all seven mapped cases failed as
  `behavior_assertion`, collection OK. It is retained with installed
  `askit inner-loop checkpoint-run`; the earlier Red remains retained too.
- Current Green source passes all seven tests locally. The mandatory CheckPlan
  entry and public shell completion path are being added before the candidate
  commit. Use installed `askit` for workflow evidence and `./ask` only as the
  candidate behavior under test.
- After adding those callers, all seven checkpoint tests pass; the six existing
  verification-state tests pass; direct completion lookup shows the command,
  operations, and flags. `./ask sync` regenerated four runtime projections and
  `git diff --check` passes. Installed trust was refreshed for scoped executable
  changes after inspecting the completion and dispatcher diffs.
- Relevant shared patterns identified: `inner_loop.checkpoint._atomic_write`,
  `verification.state._files`, and the existing verification-state fixtures.

## Decisions and risks

- Keep checkpoint Markdown actor-supplied; the utility adds identity/status/time.
- Use same-directory atomic replacement and reject unsafe filesystem targets.
- Extend verification identity exclusion only for regular nonexecutable
  `work/<id>/checkpoints/<actor>.md`; leave the source clean gate unchanged.
- The product delegation-policy edit is expected to differ from installed
  governing policy; keep the installed-policy pin unchanged. After the candidate
  commit, pause source edits for independent review and use installed `askit` for
  final Green traceability.

## Next actions

1. Commit the candidate and report its SHA for independent review.
2. Keep source frozen while independent review and installed-runtime Green
   traceability run; then resume only on the parent's direction.
