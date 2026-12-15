# Coordinator checkpoint: agent-context-checkpoints

Updated: 2026-12-15T20:58:40.479416+00:00 (cooperative update).
Status: waiting — local checkpoint Green passed; candidate freeze and independent Review next.
Interval: ASK_SUBAGENT_CHECKPOINT_INTERVAL_SECONDS, default 60; cooperative.

## Authority and scope

Feature route on `agent/agent-context-checkpoints`; baseline `8ac8b066`.
Approved `intent.md` remains byte-for-byte unchanged; `intent-confirmation.json`
records human choice1. Human also explicitly directed implementation after Plan.
Canonical spec: `specs/current/agent-context-checkpoints.{md,json}`.
Independent Challenge PASS and Plan APPROVED are in `spec-challenge.md` and
`traceability/plan-review{,-entry}.json`. Current contracts are `plan.md`,
`test-plan.json`, `inner-loop/tasks.yaml`, and `engineering-model.json`.
Spec digest fd327f500cdb41980563dd43f5d3817f270d90330846e0c10e6a6a1b490bc0ae;
plan digest 59d82574370c4a2fbe50944fe402d7487d84d1f051cdbf30d9fb55129bc729be.
Current pin derives from reviewed `f8e6f021`; ownership includes both actor notes.
Saved model choices are in `models.yaml` and project bindings/policy: reuse them,
no repeat question. Sol high planning/review, Luna high implementation/Verify;
Astra medium only a warranted independent Challenge with recorded reason.

## Assignments and progress

- Root owns this overall coordination note and independent review coordination.
- Native `/root/context_implementation`, selected gpt-6-luna high with no history,
  is the sole committing writer. Checkpoint: `context-implementation.md`.
- AGC-CHECKPOINT running, coordinator/task base `78fa728f`; AGC-MODELS pending
  and depends on first integration. No production writer is delegated further.
- Sol-high `/root/context_spec_challenge` completed independent spec/plan/entry
  reviews. Sol-high `/root/context_plan_draft` finished the draft; artifacts are
  committed. A fresh Sol reviewer will inspect the production candidate.
- `57db2fe9` adds seven checkpoint cases; `86c7bed9` corrects fixture path.
  Red run f37873b4eeca492b9f495584d9817874 collected all7 with behavior_assertion.
  Rejected setup-error run32e4b33a846447c78590b2b14f44b952 remains history.
- Green utility, shared policy/pointers and four-runtime projections are prepared.
  Local checks exposed fixture sys.path/policy-copy/count-log issues. Corrected
  fixture-only source1969d254 reran all7 assertion Red through installed askit:
  run8878b154567f4e8f8f95dd06ee336946, retained by installed checkpoint-run.
  Green production remained unstaged during that Red. No final Green claimed.
- Baseline verification: 17 client-model tests and6 verification-state tests pass.

## Entry recovery and preservation

Initial unused state revision0 preceded an accepted-pin file. Independent entry
review approved exact preservation/reinitialization; no execution existed.
Original checkpoint8463c28083c64d2e9dbcb02a4f288e3837ecf44c remains at
`refs/ask/source-recovery/agent-context-checkpoints/unused-entry-8463c28083c64d2e9dbcb02a4f288e3837ecf44c`.
Verified bundle: `/home/mohamad/.local/state/askit/source-recovery/agent-context-checkpoints-preentry.bundle`.
SHA-verified archive: `/home/mohamad/.local/state/askit/source-recovery/agent-context-checkpoints-unused-entry-02npyjqv`.
State lock and actual Luna observation stayed intact. `edd7aec1` mechanically
expanded a historical short SHA; public cas-init and check-clean then passed.
Earlier preparation caches and exact chronology remain in Git versions of this
note and the reviewed entry artifact. All original authority/history refs remain.

## Decisions, uncertainty and next actions

Use existing artifacts and native clarification return/wait/resume; checkpoint
operational summaries with brief rationale, excluding private reasoning/secrets.
No messaging framework, watchdog, automatic replay or budget extension. Notes
confer no approval/execution/verification authority. Native obedience/live smoke
coverage is unproven; generated tests establish contract reachability only.
Pending product questions: none. Technical timing is cooperative, not hard realtime.

1. Obtain local7 Green and commit task candidate; corrected assertion Red retained.
2. Fresh independent Sol reviews production code, policy and test continuity.
   Use installed askit for governing workflow; tests exercise candidate ./ask.
   Governing policy stays frozen in the installation; no product-policy re-pin.
3. Run exact final Green, independent semantic/task review, record actual review
   and TaskResult, integrate first task. Do not weaken pinned-policy guards.
4. Execute AGC-MODELS similarly, aggregate Verify, then human Accept. Do not
   publish to develop/main. Sole writer commits this owned note at meaningful
   boundaries; keep candidate freeze/gates intact while awaiting independent work.

Workflow-command correction: using candidate ./ask for workflow incorrectly
bound the product policy under modification as governing policy. Installed
policy still hashes to the accepted3a2b145b...; product policy changed as planned.
Use installed askit for traceability/inner-loop workflow and candidate ./ask in
behavior tests/source generation. Installed workflow initially required refreshed checkout trust; writer inspected scoped executable edits and
refreshed trusted fingerprint ed013dfd..., then retained corrected Red8878....
No shared installation edits, authority weakening or new policy pin authorized.

Candidate preparation checks reported by writer:7/7 checkpoint unittest and6/6
verification-state regressions pass; command/operation/option completion checked;
./ask sync regenerated four-runtime profiles; diff whitespace check passes.
Trust refreshed for scoped executable fingerprint8c20e140... . These are local
checks, not yet committed-candidate final Green. Writer will commit this note
and its own final checkpoint, execute installed task-scoped final Green, emit
TaskResult and pause for fresh independent Sol review. Root freezes this note
while waiting on external candidate review so source/authority gates stay exact;
next safe update is after the review/integration boundary. No aggregate workstream
completion or live Cursor/Claude/OpenCode behavior is claimed.
