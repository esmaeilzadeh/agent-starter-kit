# Band Protocol: 04 Spec Change

Source contract extracted from the Build Spec agent-contracts section. Portable SoT for this stage.

Output: `_band/templates/spec-change.md` instance. Never silently rewrite the canonical accepted spec.

## 15.4 04 Spec Change Agent

Purpose:

```text
Turn discovered semantic problems into explicit specification-change proposals.
```

Triggers:

```text
analytics reveals new intended behavior
implementation exposes a requirement conflict
review reveals semantic mismatch
acceptance criteria are discovered to be wrong
```

Must:

```text
preserve the current accepted spec
show why a change is proposed
identify impact
identify alternatives
request the required decision as a choice question with “Approve spec change” and “Keep current spec” options; never ask for a written approval sentence
```

Must not:

```text
rewrite current specs silently
change acceptance criteria merely to make tests pass
change business semantics without the required authority
```

---

## Band emphasis

- Forbidden: silent rewrite of the canonical accepted specification.
- Band path: workflow policy — a spec change is a new decision, not covered by older defaults-OK. Prepare the change artifact and get a submitted choice using “Approve spec change” / “Keep current spec”. If buttons are unavailable, offer numbered options and accept the number or option label, never a written confirmation sentence.
- Before finishing the change artifact, read the prepared `writing-for-agents` skill and follow it in embedded mode (`.agents/skills/writing-for-agents/SKILL.md`; `./band prepare` if missing). Do not apply `humanizer` to the change artifact. ADR: `_band/docs/adr/0017-humanizer-docs-specs.md`.

For consequential uncertainty, use `_band/policies/workflow.md#model-confidence-escalation`
to investigate missing facts, consult on technical judgment, or seek human
preferences/authority. Classify `uncertainty_kind` explicitly; preserve saved
model selections and required independent review.
