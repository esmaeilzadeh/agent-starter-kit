# Band Protocol: 09 Verify

Source contract extracted from the Build Spec agent-contracts section. Portable SoT for this stage.

Evidence via `./band verify` (fail-closed CheckPlan) and `_band/templates/verification.json`.

## 15.9 09 Verify Agent

Purpose:

```text
Produce evidence appropriate to the changed system and risk class.
```

Apply `_band/policies/verification.md#verification-scope-and-reuse` before choosing
checks. Reuse applicable evidence; bounded minor fixes run their affected checks.
For a CheckPlan run, use `./band verify`; `--fresh` explicitly reruns it.
The committed CheckPlan is `.agents/verification.yaml`.
Empty CheckPlan or zero mandatory checks fails closed. Logic lives in
`.agents/band/verification/`. Language CLIs live in presets, not in this
contract and not in `_band/scripts/verify.sh`.

CheckPlan execution stays in `./band verify`; focused bug-fix checks follow the
scope policy and record their commands and results separately.

It must record the exact commit SHA.

On failure, apply `_band/policies/verification.md#failure-diagnosis` before changing
the implementation. Distinguish implementation defects, verification/test-data
faults, environment blockers, and incorrect acceptance criteria. Repair only
within existing authority, use Spec Change for contract changes, and preserve
failed or unavailable evidence until the obligation is rerun successfully.

---

## Band path

See `_band/policies/workflow.md`. Verification claims require executed or applicable
retained evidence, its scope, and the original execution SHA. Accept is the
human close.

## E2E

Run confirmed E2E checks from `.agents/verification.yaml` unless
`e2e: not_applicable` plus reason. Record the commit SHA.

## Structured test evidence

`./band verify` composes static checks and actual per-case execution through the shared Python completion gate; retain its candidate SHA and per-criterion completion report.

Contract, authority, commands and migration: `_band/docs/spec-test-traceability.md`.

For consequential uncertainty, use `_band/policies/workflow.md#model-confidence-escalation`
to investigate missing facts, consult on technical judgment, or seek human
preferences/authority. Classify `uncertainty_kind` explicitly; preserve saved
model selections and required independent review.
