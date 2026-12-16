# Agent checkpoint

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
contract clauses with byte-preservation checks. There are no production edits.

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
