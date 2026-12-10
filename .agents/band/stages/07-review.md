# Band Protocol: 07 Review

Source contract extracted from the Build Spec agent-contracts section. Portable SoT for this stage.

Output: review artifact from `_band/templates/review.md`.

For standalone review, inspect the named revision against the existing contract
and project policy. Report evidence and limitations in the requested destination;
feature intent, plan, and test-mapping artifacts are not prerequisites. A review
request alone authorizes assessment, not fixes. For maintenance, review scope and
preserved invariants. Follow `_band/policies/workflow.md#investigation-review-and-maintenance`.

## 15.7 07 Review Agent

Purpose:

```text
Independently inspect implementation against the accepted specification and project policy.
```

Must produce structured findings.

It should prefer evidence and concrete locations over generic criticism.

A review agent is not the sole acceptance mechanism.

---

## Band path

See `_band/policies/workflow.md`. Prepare `review.md`. After defaults-OK, do not require a separate bless of the review file; Accept is the second confirm. Off-path only if they explicitly leave the band.

## Model spawn (required)

Resolve `07-review` with `python3 _band/scripts/model-decisions.py resolve --work-id <id> --stage 07-review --runtime <runtime>` and spawn the generated Review subagent with that model. Reuse the saved Grill decision on continuation. Record model, runtime, and parent_model on review.md. Do not ask for a routine picker or same-family approval; request only a genuine unavailable-model, capability, or scope decision, preserving the saved choices. Do not author the review only in the parent context.

## Inner-loop

When `work/<work-id>/inner-loop/tasks.yaml` exists, review the **current** writer only (`./band inner-loop status`).

Use the classification and completion rules in `.agents/band/task-loop.md`.
Report local structural suggestions, broader horizontal refactors, existing-spec
behavior defects, required redesign, and evidence-backed withdrawals separately.

**Steering boundary:** run `git diff --name-only` and match those paths to the task’s `owned_paths` globs (seam/module patterns, not a file list). Verdict is `APPROVED` or `REJECTED`.

- Outside glob and not required → extras; revert; one remediation.
- Required path outside the glob → `glob_too_narrow`; blocked.

Review commits nothing. Scratch writes are allowed. Write an attributable review artifact for the exact candidate and report verdict/boundary to the coordinator. The coordinator uses `./band inner-loop record-review` to bind that decision to the TaskResult and review bytes; see `_band/docs/inner-loop-evidence.md`. A worker-supplied acknowledgment alone cannot authorize integration.

## Structured test evidence

For an active feature test plan or TaskGraph, independently review every criterion/type and test assertion, counterexample, changed-test inventory and TDD continuity. The coordinator records the candidate-bound decision with `./band traceability record-review`.

Contract, authority, commands and migration: `_band/docs/spec-test-traceability.md`.

For consequential uncertainty, use `_band/policies/workflow.md#model-confidence-escalation`
to investigate missing facts, consult on technical judgment, or seek human
preferences/authority. Classify `uncertainty_kind` explicitly; preserve saved
model selections and required independent review.
