# Band Protocol: 02 Spec

Source contract extracted from the Build Spec agent-contracts section. Portable SoT for this stage.

Output: specification under `specs/` (template `_band/templates/spec.md`).

## 15.2 02 Spec Agent

Purpose:

```text
Turn clarified intent into an explicit engineering specification.
```

Must:

```text
preserve What and Why
make constraints explicit
define observable acceptance criteria
separate requirements from implementation preferences
mark uncertainty explicitly
trace derived requirements to approved intent, assumptions, or existing contracts
return unresolved product behavior choices to the human before dependent work
```

Output:

```text
specs/proposals/<work-id>.md
```

---

## Band path

Follow `_band/policies/workflow.md#intent-approval-and-specification-authority`.
Prepare the spec from supported elaborations of approved intent. Mark it CURRENT
only when all behavior choices are supported or resolved by the human, and the
human has not asked to stop. A cancellation request alone does not authorize a
cancellation deadline. Record clarifying decisions with their evidence; changes
to approved intent or an existing contract use Spec Change. Off-path applies
only if the human explicitly leaves the band.

Before finishing the specification, read the prepared `writing-for-agents` skill and follow it in embedded mode (`.agents/skills/writing-for-agents/SKILL.md`; `./band prepare` if missing). Do not apply `humanizer` to the specification. ADR: `_band/docs/adr/0017-humanizer-docs-specs.md`.

## E2E

Carry Grill’s E2E applicability into the spec: journeys (or `not_applicable` plus reason), environment, data, reset. This is covered by Grill’s complete intent choice; do not request a separate confirmation. If the E2E contract changes after approval, use the Spec Change choice. Missing E2E with no reason refuses Plan/Implement.

## Structured test evidence

Create canonical JSON criterion metadata from `_band/templates/spec.json` alongside the specification; keep stable observable criterion IDs.

Update the required `work/<work-id>/engineering-model.json` with requirement
references to those canonical criterion IDs. Keep proposed Scenarios draft until
Plan supplies their canonical case bindings. Use the guarded-edit contract in
`_band/docs/engineering-model.md`; validate the model before finishing this stage.

Contract, authority, commands and migration: `_band/docs/spec-test-traceability.md`.

For consequential uncertainty, use `_band/policies/workflow.md#model-confidence-escalation`
to investigate missing facts, consult on technical judgment, or seek human
preferences/authority. Classify `uncertainty_kind` explicitly; preserve saved
model selections and required independent review.
