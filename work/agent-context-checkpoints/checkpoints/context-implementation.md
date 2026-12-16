# Resume checkpoint — 2026-12-16T04:58:21.306102+00:00

Native writer was interrupted by root for the human-requested early commit/push. Current source fixes remain UNFINISHED. Three added review regressions in existing M02/M03 reproduced locally against2d489035; root will commit only tests and owned operational notes and push the feature branch. Next: inspect Git/actual runner/retained TaskResult and current coordinator.md; obtain valid immutable regression Red, repair R1-R3, then exact Green and independent re-review. Do not reuse old passing result for new HEAD. The root public REJECTED/boundaryok decision and actual probe history remain retained locally; no final Verify/Accept claimed.

# Agent checkpoint

Updated: 2026-12-16T04:56:31Z. Status: preparing assertion-only Red atop
`2d489035f3e3ced9bee6edb3381dd4bdaa49e088` after independent Sol review
rejected that exact candidate (boundary ok; R1–R3). Parent authorized findings
in `inner-loop/evidence/AGC-MODELS-review-2d489035.md`; AGC-MODELS remains
running. M02 now measures all three probes before asserting: on the current
candidate, ordinary inherited confirm succeeds but reloaded models/efforts and
generated profiles mismatch (Challenge resolves Astra); latest-accessible is
shown but resolves Luna instead of catalog-ordered Luna-newer; numeric client
setting 17 is rewritten as 0. M03's pre-project dynamic plan compatibility
probe passes. Next: commit tests and authorized notes only, run installed task
Red against that immutable snapshot, then make the smallest source repairs.
Previous candidate and rejected review remain immutable. Latest human instruction authorizes an early checkpoint commit and feature-branch push because the token budget is nearing its end; do not publish to develop/main or merge.

Status: running. Feature: agent-context-checkpoints. Selected implementation
identity: gpt-6-luna, high. This is an operational checkpoint, not approval or
execution authority.

## Current task

AGC-CHECKPOINT candidate `07c25c00e0faf927daa992da641278b16a708660` was
independently approved and integrated at `d8ca3369dfd58b893d36810eaf0e92e488ba6b13`.
TaskGraph revision 20 admits AGC-MODELS on that base. No model-task production
changes have been made.

## AGC-MODELS Red preparation

Exactly five standalone cases map to M01–M05 in
`_ask/tests/test_agent_models.py`. The temporary-project fixture initializes
Git metadata because candidate sync uses Git-private transaction state. Test
coverage now includes direct proposal/precedence APIs, all stage efforts,
project/runtime isolation, exact-choice stability under a newer catalog,
native identifiers, fresh seeding and upgrade isolation, malformed and
unverifiable submissions, unsafe project paths, and generated Grill/Challenge
contract clauses with byte-preservation checks. Production edits are present in the working tree but remain excluded from the test-only candidate and Red snapshot.

The first candidate test commit `f94767681c0a962fe32a134f6ad8402c66c20549`
preceded Red but did not yet contain all accepted assertions. Its first run
had four intended missing-project CLI assertion failures and one fixture Git
metadata failure; that setup failure is not Red. After correcting the fixture
and expanding the five existing IDs, candidate discovery again collects all
five cases and each fails via an assertion: M01's proposal policy, M02's
project-scoped CLI, M03's project change CLI after direct API precedence
checks, M04's submission CLI, and M05's missing generated Grill contract.
Checkout trust was refreshed through installed `askit trust` after review of
the scoped change set. `askit session` and `askit access-check` pass.

Next: commit the completed assertions and owned operational notes, then run and
retain installed task-scoped AGC-MODELS Red against that immutable commit.
Implement only after valid Red. Preserve legacy workstream APIs and settings;
keep project consent isolated by project and runtime, use explicit model/effort
evidence, and never infer identity or client consent. Root owns
`coordinator.md`; its current authorized task-state update is included at this
meaningful commit boundary.

## Red continuity correction

The first installed AGC-MODELS Red is retained at candidate
`8f350ac3922d0dd08df7eae9d33141f1bbb92d16`, run
`3bbc66e253474155b51575c54f44bae3` (collection OK; all five cases
`behavior_assertion`; digest
`a00992ad4e3c119adc7e575098b87b8567fc3ac1ebb6d5be8d3c9e1fdbdde039`). A
pre-production contract review found that M01 asserted project exact policy
through the legacy workstream `show(work_id)` API. To preserve legacy
workstream semantics, M01 now guards and calls the new `show_project(runtime)`
proposal API directly. The retained Red predates this specific API seam and is
not claimed to cover it. Local discovery still collects exactly five tests and
all fail by assertion. Next: commit this narrow test correction and produce a
fresh immutable installed Red before any model production edit.


## M05 fixture correction

The corrected M01 seam Red is retained at candidate
`0410ef5fceb31e85242ef51b6dced4320b23ce86`, run
`49c10edb5ac94effaae0803839cefbfe` (collection OK; all five mapped cases
`behavior_assertion`; digest
`b4740375a284d01414b765ff58cef2cc35ceac08b8b301b3c3bff0245a1a3ad1`).
The subsequent local M05 pass exposed fixture defects only: invalid payloads
now retain a complete stage matrix so validation reaches the targeted unknown
stage/model/effort; generated contract checks normalize whitespace without
weakening required clauses; artifact setup uses `exist_ok=True` because the
contract-generation path already creates the directory. All five named tests
pass locally against the current working tree. This correction does not change
product assertions or claim historical Red for the new fixture path. Next:
commit test and owned notes only, refresh installed checkout trust, and run a
fresh immutable task-scoped Red with production paths excluded.

## Reproduced project-consent defects and regression Red

Root reproduced two accepted-contract defects in the in-progress implementation:
project `submit` without an explicit `submission` currently succeeds because the
CLI defaults to `confirm`; and a legacy-saved existing workstream with Codex,
LOW risk, exact policy, and no overrides changes its full resolved model/effort
table after project consent. Added assertions to existing M04 and M03 to cover
those cases without changing IDs or obligations. Local five-case run against
current candidate code failed only those assertions: M04 accepted the missing
choice, and M03 changed the table. The affected 17-test client-model regression
run also failed `test_decision_persistence`: the established exact-override row
now includes `reasoning_effort: high`, where the legacy contract expects that
field absent. Preserve this as compatibility evidence and correct precedence.
No source project consent has been saved. Next: commit the current in-scope
implementation with these regressions as the immutable Red candidate, retain
its task-scoped run, then fix only explicit-choice validation and existing
workstream/project precedence before Green. Keep existing workstream choices
and runtime-specific consent isolated.

## Unsupported-runtime defect Red

Root reproduced a third M04 validation defect: a complete selection submitted
with `runtime=unsupported-runtime` and otherwise valid native catalog evidence
currently returns success and writes a confirmed plan under that unsupported
runtime. Added a preservation assertion to M04 using the existing fixture
adapter; local five-case execution now fails only this assertion while M03 and
the explicit-choice M04 assertion pass after their fixes. The 17-case legacy
client-model regression suite also passes after removing unrequested runtime
effort fields from existing selection output. Next: commit this failing runtime
case with the already corrected scoped implementation, retain an immutable Red
that captures unsupported-runtime acceptance, then reject unsupported runtime
before capability lookup or file mutation. Preserve the earlier two-defect Red
at 5f1c94ee and the original feature Red history.

## Generated caller Red

Root found that the existing sync-runtime-agents caller ignores confirmed
`model_plans`. M02 now submits all stages as Luna/high, verifies the saved and
new-workstream CLI choices, then invokes public `./ask sync` and checks every
generated Codex stage model and effort. Local execution fails only M02 because
`kit-00-explore.toml` still contains the runtime default Sol/medium. This is an
in-scope affected caller, not an expansion: the TaskGraph already assigns
`sync-runtime-agents.py` and generated projections to AGC-MODELS. The unsupported
runtime validation fix is staged as working source but not yet Green evidence.
Next: commit that fix with this M02 regression as an immutable Red candidate,
retain its exact failure, then make the generator use the same project/runtime
selection and confirmed-workstream precedence as the CLI.

## Candidate Green boundary

After the shared helper deduplication and explicit attributed source project
submission, `./ask sync` succeeded and post-consent checks passed: the five
AGC-MODELS cases, 17 client model-decision tests, and six verification-state
tests. The attempted precommit `PYTHONDONTWRITEBYTECODE=1 ./ask verify --fresh`
returned exit 1 before checks, reporting `tracked legacy traceability logs need
explicit cleanup` and `candidate changed delegation policy`; it is not Green
evidence and no cleanup or policy re-pin was attempted. Parent canceled the
aggregate run until all tasks integrate. User instruction authorizes a push
after all work is complete; do not push this interim candidate or publish to
develop/main.
