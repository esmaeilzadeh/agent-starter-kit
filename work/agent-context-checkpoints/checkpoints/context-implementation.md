# AGC-CHECKPOINT implementation checkpoint

Status: running. Task: AGC-CHECKPOINT. Workstream: agent-context-checkpoints.
Updated: 2026-12-16 (cooperative update).

## Scope and authority

Implementation and local verification repairs remain within AGC-CHECKPOINT's
approved test path and existing seven named cases. The accepted spec, task, and
ownership are unchanged. This note records operational state and grants no
execution, approval, runner, or verification authority.

## Current state

- Source candidate remains `634b447a16cb7ce34ae4f67114a0696d3f1512f4`;
  AGC-CHECKPOINT is running and AGC-MODELS pending.
- Valid assertion Red remains fixture candidate
  `1969d25482ca214446b1387ad53827c1be06027b`, installed run
  `8878b154567f4e8f8f95dd06ee336946`, all seven mapped cases failing as
  `behavior_assertion`, collection OK. It is retained. Earlier setup-error and
  assertion attempts remain historical evidence and are not relabeled.
- Original Green run `8d91faa85d37451e8d321d1e79890a6d` is retained. Independent
  Sol-high review of `634b447a` was recorded REJECTED/boundary-ok at TaskGraph
  revision 10; its durable findings are
  `work/agent-context-checkpoints/inner-loop/evidence/AGC-CHECKPOINT-review.md`.
- Authorized verification-only remediation strengthens existing C01–C07:
  interval default/override boundaries; byte preservation after failed due;
  unsafe read coverage; full coordinator/child clarification and resume journey;
  exact generated policy clauses and all runtime stages; isolated symlink
  receipt invalidation, note-only clean rejection, and complete no-authority
  language. Initial local runs found only test expectation issues: traversal
  diagnostics echoed the test identifier, policy text wrapped clauses across
  lines, Codex says "this assignment’s own history," and executable removal
  itself invalidates a receipt. Assertions now account for those observed
  details. No production defect was demonstrated, so production code is frozen.
- Current edits are confined to `_ask/tests/test_agent_checkpoints.py` plus this
  operational note and the parent-owned coordinator note. The parent's review
  evidence and runtime execution lock are preserved.

## Next actions

1. The seven focused tests pass locally (7/7, exit 0) using candidate behavior;
   the first two runs exposed only fixture/assertion expectation issues, now fixed.
2. No structural production cleanup applies: the review findings are test coverage
   gaps and no production defect was demonstrated.
3. Record honest continuity: newly strengthened assertions do not gain a
   historical Red claim; preserve Red `8878b154` as evidence for the original
   assertions only.
4. Commit the corrected test candidate, this note, and the parent-owned coordinator
   note after the coordinator freezes it; retain private TaskResult via installed
   `askit`, request fresh independent Sol review, and freeze source pending review.
