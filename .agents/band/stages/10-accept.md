# Band Protocol: 10 Accept

Source contract extracted from the Build Spec agent-contracts section. Portable SoT for this stage.

Acceptance artifact from `_band/templates/acceptance.md`; record commit SHA.

The feature gates below apply to feature workstreams. Investigation/review closes
with the requested report, source revisions, evidence, and limitations; maintenance
closes with its scoped work record, review, and verification. Preserve explicit
stops and any required risk approval. Follow
`_band/policies/workflow.md#investigation-review-and-maintenance` rather than
manufacturing feature artifacts to close these routes.

## 15.10 10 Accept Agent

Purpose:

```text
Assemble evidence and decide whether the work is eligible for acceptance under policy.
```

Possible outcomes:

```text
AUTO_ACCEPT_ELIGIBLE
HUMAN_APPROVAL_REQUIRED
REJECT
```

The agent must explain the outcome and cite evidence.

Human approval remains mandatory where delegation policy requires it. Ask it as a choice question with “Accept workstream” / “Request changes” options; never ask the human to write an approval sentence. If buttons are unavailable, offer numbered options and accept the number or option label.

## Context-engineering audit

Refuse Accept when `work/<work-id>/context-audit.md` is missing or any
checklist ID in that file is `open`. Closed IDs are `pass` or a Spec Change
link. Record the audit path and SHA on `acceptance.md`.

---

## Band path

See `_band/policies/workflow.md`. **Accept is the second on-path confirm** (after defaults-OK). Present “Accept workstream” / “Request changes” as selectable choices and wait for a submitted Accept choice; do not auto-close without it unless delegation says AUTO_ACCEPT_ELIGIBLE and policy allows.

## Structured test evidence

Run `./band check-workstream <work-id> --acceptance`; a task report or edited pass field cannot authorize workstream completion. Retain context-audit and semantic acceptance requirements.

Contract, authority, commands and migration: `_band/docs/spec-test-traceability.md`.

For consequential uncertainty, use `_band/policies/workflow.md#model-confidence-escalation`
to investigate missing facts, consult on technical judgment, or seek human
preferences/authority. Classify `uncertainty_kind` explicitly; preserve saved
model selections and required independent review.
