# Specification Challenge

## Model and scope

- Verdict: **PASS** for specification revision 1 at source `01a371b8`.
- Reviewer: independent assignment `context-spec-challenge`.
- Model: `gpt-6.1-sol`, reasoning effort `high`; runtime: `codex`.
- `parent_model`: unavailable; no parent identity inferred.
- Saved stage resolution returned `gpt-6.1-sol`; no Astra exception used.
- Route: review. This assessment authorizes no implementation or acceptance.

## Specification and authority

Reviewed `specs/current/agent-context-checkpoints.md` and canonical criteria in
`specs/current/agent-context-checkpoints.json`, revision 1. Canonical spec digest:
`fd327f500cdb41980563dd43f5d3817f270d90330846e0c10e6a6a1b490bc0ae`.

The recorded complete-intent approval matches the current `intent.md` SHA-256
`d6c6508a11eeb59b94ec996c2df7b8a57428683d6999cfa6c361321a4abc58ef`.
Also reviewed `explore-map.md`, the workstream `models.yaml`, project model
bindings, project workflow additions, and the installed stage/traceability rules.
Writing for Agents was applied in embedded mode.

The specification follows the approved fresh-context, native clarification,
cooperative checkpoint, recovery and one-time project model decisions. The small
checkpoint utility and verification-output treatment are bounded engineering
details supporting durability and existing verification reuse. They do not add
a scheduler, messaging service, duplicate handoff, or new approval authority.

## Ambiguities and conflicting constraints

No blocking ambiguity or unsupported product choice found. The timing rule is
explicitly cooperative: test a due decision at an execution boundary; do not
interpret default 60 seconds as a guarantee during a blocked native call.
Transition updates and completion remain required independently of elapsed time.

Fresh applies to a new assignment's coordinator transcript. Mandatory runtime
instructions, selected artifacts, relevant code and same-assignment resumption
remain available. This is compatible with clarification and replacement-child
recovery; an unrelated new assignment cannot inherit an old child's history.

Checkpoint summaries cannot approve changed requirements, prove verification,
replace runner state, or authorize replay. Their clean-tree treatment must stay
separate from verification-result reuse: excluding regular notes from input
identity does not grant permission to ignore unreconciled source changes.

## Counterexamples and required coverage

These are obligations for the independent test-plan review, not new criteria.

| Criterion | Concrete counterexample to reject | Required observation |
| --- | --- | --- |
| AGC-01 | A runtime profile points to a stage but never reaches the shared contract; a missing answer is supplied only through inherited coordinator chat. | Generate all four runtime formats and trace the contract pointer. Inspect fresh-start/resume notes against each native mechanism and exercise artifact-backed waiting/answer/resume. |
| AGC-02 | `0`, a negative, a fractional or nonnumeric interval replaces a valid note; a transition is suppressed because the timer is not due. | Default, positive override, due/not-due and invalid-setting tests; invalid inputs preserve prior bytes. Transition saves bypass due gating. |
| AGC-03 | Child ID `coordinator`, traversal, or a symlinked ancestor aliases another actor or outside file; replacement fails after a valid old save. | Reject actor/path aliases, unsafe parents and leaf targets, executable/nonregular targets; outside files and old complete bytes remain unchanged on failure. Different assignments retain distinct paths. |
| AGC-04 | Recovery trusts a stale narrative saying a write or approval happened, then repeats the write without reading Git, runner state or referenced authority. | New-process read recovers exact summaries and references; instructions require actual-state, budget and authority checks before continuation. Verify the operational-content contract in emitted policy. |
| AGC-05 | Project A's confirmed plan appears as confirmed in project B or another runtime; inheritance rewrites a legacy workstream override. | Separate disposable project/runtime fixtures, precedence checks and failed submissions that preserve previous consent. Unsupported capability produces a missing decision rather than silent substitution. |
| AGC-06 | Installing source defaults marks a new client confirmed, or a warranted Astra challenge permanently changes the Sol default. | Assert the exact proposed matrix and exact implementation policy while unconfirmed; only a submitted client choice creates local consent. An exception records its reason and actual model without changing the saved default. |
| AGC-07 | A checkpoint-only edit and a real source edit occur together, or a Markdown path becomes executable/symlinked, and old verification is reused. | Reuse may survive regular checkpoint-note changes; real source changes and unsafe file modes still invalidate it. Verify the clean gate remains effective independently. |

## Existing-code evidence and scope limits

Inspected `_ask/scripts/inner_loop/checkpoint.py` for existing safe-path and
same-directory atomic-write patterns, `_ask/scripts/inner_loop/clean.py` for
retained-runtime cleanliness rules, `.agents/ask/verification/state.py` for
regular/nonexecutable output identity, `_ask/scripts/model-decisions.py` for
save/show/resolve and legacy exact choices, and `_ask/policies/delegation.md` for
authority and one-writer boundaries. These patterns support the specification;
this review does not certify their future implementation changes.

No migration of old model consent is authorized: existing unsubmitted projects
remain unconfirmed, existing workstream history stays authoritative, and no
historical live-runtime or TDD evidence may be invented. No review-only criterion
or special review-only approval is requested; all seven criteria use tests.
Policy-content assertions can verify the required instructions, while native
behavior claims require actual authenticated runtime evidence.

## Recommended clarifications and verdict

No spec clarification or human decision is required before planning. Preserve
the distinctions above in help, policy and the concrete test cases. **PASS** is
bound to the stated spec digest. The test-plan digest and its independent
APPROVED decision are pending a prepared test-plan; this report cannot substitute
for them.

No production changes, live runtime smoke tests, or implementation verification
were performed. Generated-contract tests alone cannot prove every runtime/model
obeys fresh-context, timing or recovery instructions.
