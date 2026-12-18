# Inner task loop

This is the canonical lifecycle for each implementation task when a task graph
is active. The current task graph owns task order, dependencies, steering paths,
retry limits, and evidence transitions.

For fresh child assignments, clarification returns, and interruption recovery,
follow `_band/policies/delegation.md`. Save a concise checkpoint at transitions
and completion; the note records state but does not advance TaskGraph authority.

## Lifecycle

For a reported bug, use the reproduction-first path in
`_band/policies/workflow.md`: reproduce the observed fault against the existing
contract before writing its regression test. Keep Red focused on that failure,
make the smallest fix, and retain other accepted edge guards as Green checks.
Do not turn hypothetical failure modes into separate Red targets or tests.

For each behavioral slice, capture the failing behavior at an immutable Red
revision, implement the smallest Green change, then Refactor while preserving
behavior and keeping the checks green. Once the task's slices are complete,
request an independent review of the current candidate. A structural cleanup
does not need a manufactured behavior test; explain its classification and keep
existing checks green. Record an explicit no-applicable-cleanup outcome when a
Refactor pass finds nothing useful to change; do not invent cosmetic edits.

Classify by task responsibility, not only by file ownership. A local suggestion
is code introduced or directly affected by this task, within its task outcome.
A broader suggestion concerns work beyond the task outcome, even when its files
match a wide `owned_paths` glob. If the boundary is ambiguous or a required fix
is unsafe, stop and escalate instead of treating it as local cleanup.

Resolve review findings by class:

- **Local structural suggestion:** complete every valid suggestion within the
  task's owned paths, then request fresh review of the changed candidate.
- **Existing-spec behavior defect:** add a failing regression and run another
  Red -> Green -> Refactor cycle before fresh review.
- **Broader horizontal refactor:** leave the implementation unchanged and keep
  an attributed `.later` draft tagged `refactoring` for coordinator review.
- **Accepted requirements or contract must change:** stop and use Spec Change;
  do not call it optional refactoring or expand the task silently.
- **Mistaken or withdrawn finding:** preserve evidence and the reviewer's
  evidence-backed withdrawal; do not describe unfinished local cleanup as
  complete.

After any candidate change, discard stale approval, rerun applicable checks,
commit the candidate, and obtain independent review bound to that exact
candidate. The coordinator integrates only after the current candidate has
approved review and passing checks. Failed checks, stale/rejected approval, or
exhausted retries block or escalate; they never authorize integration.

The reviewer records broader-refactor drafts in the candidate-bound runtime
review evidence at `work/<work-id>/inner-loop/evidence/`, including a stable
slug, source task, reviewer/finding identity, candidate SHA, affected task
responsibilities, proposed What/Why, and publication status. On interruption,
the coordinator recovers this handoff from the exact candidate review evidence,
deduplicates it against existing cards by slug and substance, and preserves its
status. Do not create or commit `.later` source cards while any writer or
resumable candidate remains. Only after all candidates integrate and no writer
remains may the coordinator materialize drafts from `_band/templates/later-work.md`
and publish them through normal `develop` integration. Do not switch a task
writer's branch to publish a card.

The outer workflow still performs aggregate verification and Accept. It does
not add unconditional task Review or Refactor passes outside this loop.
Stage 08 Refactor resolves findings through the routes above; only the structural
route is the behavior-preserving TDD Refactor step. Diagnose failed checks using
`_band/policies/verification.md#failure-diagnosis` before choosing a repair route.
When a pending task needs explicit recovery adoption, follow the reviewed
recovery procedure in `_band/docs/inner-loop-evidence.md`.

### Publish meaningful progress

After integration or interruption and before another writer, publish compact
Git milestones with `./band inner-loop publish-evidence <work-id>`. Preserve
rejected reviews and corrected submissions in checkpoint history. Running task
refs defer publication until the safe boundary; keep the reviewed source SHA.
A failed publication blocks the next writer. See `_band/docs/inner-loop-evidence.md`
for retained runtime caches, exact retries and privacy.

For consequential uncertainty, apply `_band/policies/workflow.md#model-confidence-escalation`
using the central decision operation. Consultation preserves independent review,
verification and human authority.
