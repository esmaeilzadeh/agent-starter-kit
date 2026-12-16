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

Drafted exactly five standalone cases in `_ask/tests/test_agent_models.py` for
M01–M05. The temporary-project fixture now initializes Git metadata because
candidate sync uses Git-private transaction state. Candidate-local discovery
collects all five tests; all five fail via ordinary assertions. Four fail at
the required public `model decision ... --project` success assertion because
the candidate CLI currently requires `--work-id`; M05 fails its expected Grill
guidance assertion because the project submission contract is not yet present.
The first failed run before fixture initialization is retained only as setup
diagnostic and is not claimed as Red.

Next: commit only this test file and the two owned operational checkpoints,
then run and retain installed, task-scoped AGC-MODELS Red against that immutable
commit. Implement only after valid Red. Preserve legacy workstream APIs and
settings; keep project consent isolated by project and runtime, use explicit
model/effort evidence, and never infer identity or client consent. Root owns
`coordinator.md`; its current authorized task-state update is included at this
meaningful commit boundary.
