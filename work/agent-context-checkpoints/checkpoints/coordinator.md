# Coordinator checkpoint: agent-context-checkpoints

Status: waiting for model-plan confirmation; complete-intent confirmation follows.
Updated: 2026-12-15 (current session; no timed checkpoint writer installed yet).
Checkpoint interval: `ASK_SUBAGENT_CHECKPOINT_INTERVAL_SECONDS`, default `60`.

## Objective and authority

Implement the shared fresh-context, clarification, and coordinator/child recovery
contract in `../intent.md`. The user requested the feature and said `ok go with
it`; required complete-intent and model choices have not yet been presented and
must not be inferred. No production implementation is authorized through the
feature gate yet. Trust for this checkout was explicitly requested earlier and
recorded after the latest go-ahead.

## Current work

- Branch: `agent/agent-context-checkpoints`.
- Baseline: `8ac8b0666f8b40fa7a2afa36a2f2e313b41bd0d4`.
- Route: feature. Stage: 01 Grill preparation.
- Prepared `intent.md` and `explore-map.md`; used guarded Engineering Model edit
  for purpose, pending decisions, and the cooperative-timing assumption.
- Initial-stage intake used a new standalone seed; no explicit subject or
  recorded association was supplied, and no existing product owner was inferred.
- No child assignments or active writers exist.

## Decisions and uncertainties

Use existing artifacts and native clarification/return/resume. Do not create a
messaging framework or duplicate handoff. Record useful operational summaries
and brief decision reasons, excluding private chain-of-thought and credentials.
Checkpoints do not replace runner state, grant approval, or extend budget.
Native context controls differ; inspect the active tool schema. Timing is
cooperative and can be delayed by a tool call. No live runtime smoke test yet.

## Evidence

`askit session`, `askit access-check`, and `askit check-clean` passed before
scaffolding; `askit start-work agent-context-checkpoints` created the work branch.
`./ask stage-intake --stage 01-grill` returned no diagnostics.
Model validation passed before the guarded preparation edit. Official vendor
findings and CLI versions are retained in `../explore-map.md`.

## Next actions

1. Validate and commit the prepared workstream.
2. Present the full resolved stage-model table and ask Confirm model plan /
   Change selected models; save only the submitted choice.
3. Present the complete committed intent and assumptions for approval; record
   the submitted choice against its digest.
4. Continue Spec, independent Challenge, Plan, and the implementation entry gate
   only within those approvals. No source changes have been made.
