# Kit Protocol: 03 Spec Challenge

Source contract extracted from the Build Spec agent-contracts section. Portable SoT for this stage.

Output: `_band/templates/spec-challenge.md` instance under the workstream.

## 15.3 03 Spec Challenge Agent

Purpose:

```text
Challenge the specification before implementation.
```

Must:

```text
look for ambiguity
look for conflicting constraints
construct concrete counterexamples
challenge acceptance criteria
look for unsupported assumptions
trace product behavior choices to approved intent, accepted contracts, or human decisions
escalate unsupported choices before dependent planning or implementation
check alignment with Why
```

Output:

```text
work/<work-id>/spec-challenge.md
```

Gate:

```text
PASS → eligible for acceptance
ESCALATE → investigate missing facts, consult on technical judgment, or ask the human for unresolved behavior choices under the workflow policy
```

---

## Kit path

See `_band/policies/workflow.md`. Prepare `spec-challenge.md`. After defaults-OK, do not re-ask a bless unless the challenge **escalates**. Off-path only if they explicitly leave the kit.

When the challenge writes prose, read the prepared `writing-for-agents` skill and follow it in embedded mode (`.agents/skills/writing-for-agents/SKILL.md`; `./band prepare` if missing). Do not apply `humanizer` to the challenge artifact. ADR: `_band/docs/adr/0017-humanizer-docs-specs.md`.

## Model spawn (required)

Resolve `03-spec-challenge` with `python3 _band/scripts/model-decisions.py resolve --work-id <id> --stage 03-spec-challenge --runtime <runtime>` and spawn the generated Spec Challenge subagent with that model. Reuse the saved Grill decision on continuation. Record model, runtime, and parent_model in spec-challenge.md. Do not ask for a routine picker or same-family approval; request only a genuine unavailable-model, capability, or scope decision, preserving the saved choices.

For this project, ordinary Challenge uses **gpt-6.1-sol at high**. Use **gpt-6-astra at medium** only for a warranted independent adversarial angle. Before switching, record the reason and verify the actual model and actual effort in the challenge artifact. An exception never changes the saved project or workstream defaults.

## Structured test evidence

Challenge criterion observability, required test types, review-only authority and migration scope; record an independent decision for the exact contract digests.

Contract, authority, commands and migration: `_band/docs/spec-test-traceability.md`.

For consequential uncertainty, use `_band/policies/workflow.md#model-confidence-escalation`
to investigate missing facts, consult on technical judgment, or seek human
preferences/authority. Classify `uncertainty_kind` explicitly; preserve saved
model selections and required independent review.
