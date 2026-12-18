# Review

## Model

- Reviewer model: `gpt-6-luna`, xhigh
- Runtime: ChatGPT Codex
- Parent model: coordinator model not exposed in the reviewer session

## Scope

Reviewed candidate `b92d5105d19c18943f79efe7bd6e990dac75dbd9` on
`maintenance/rename-karband-restart` against `work/rename-karband/scope.md`,
the recorded restart and verification checkpoints, and the 07 Review policy.
Route: behavior-preserving maintenance. Focus: active schema compatibility,
Git-ref migration and locking safety, packaging/helper paths, generated
projections, and available test evidence. No implementation or test files were
changed.

The changes write canonical `band-*` schema IDs and accept legacy `ask-*` IDs
through the new readers. Ref migration is wired into the main `band` command
dispatcher, uses an atomic `update-ref` transaction, preserves divergent refs
by refusing collisions, and takes the legacy then new lock. The completion
helper path and dispatcher references are consistent. The recorded `./band
sync` and focused package, traceability, workflow-reference, launcher, and
migration checks passed. The checkpoint says full repository verification did
not pass its three inner-loop checks and was not rerun after the final fixture
rename; this review does not treat focused checks as full verification.

## Findings

1. **High — migration can remove the only reachable authority ref through a
   destination symbolic ref.** Classification: existing-spec behavior defect
   (maintenance data-preservation contract). Location:
   [`_band/scripts/ref_namespace.py`](/tmp/karband-restart.zI3ebGhF/repair/_band/scripts/ref_namespace.py:80).
   The source ref's symbolic form is rejected at lines 75–78, but the
   destination is inspected only with `git rev-parse --verify`. That command
   resolves a symbolic destination. If, for example,
   `refs/band/references/alpha` points symbolically to
   `refs/ask/references/alpha`, it resolves to the same object ID, so the code
   marks the destination as already present, omits `create`, and deletes the
   legacy ref in the transaction at lines 87–93. The destination is then
   dangling and no longer retains the legacy commit. Inspect the destination's
   symbolic-ref status and fail closed before starting the transaction; add a
   regression case that verifies both refs remain unchanged.

2. **Medium — user-facing launcher errors still use retired product names.**
   Classification: existing-spec behavior defect (maintenance scope mismatch).
   Locations: [`karband`](/tmp/karband-restart.zI3ebGhF/repair/karband:523),
   [`karband`](/tmp/karband-restart.zI3ebGhF/repair/karband:534),
   [`karband`](/tmp/karband-restart.zI3ebGhF/repair/karband:548),
   [`karband`](/tmp/karband-restart.zI3ebGhF/repair/karband:566),
   [`karband-bootstrap.sh`](/tmp/karband-restart.zI3ebGhF/repair/_band/scripts/karband-bootstrap.sh:7),
   and [`launcher-trust.py`](/tmp/karband-restart.zI3ebGhF/repair/_band/scripts/launcher-trust.py:73).
   Common failure paths still say “Ask-based”, “ask is not applicable”, or
   refer to “the kit checkout”. Update those messages to the Karband/Band
   names. This finding does not include the deliberate `.ask` compatibility
   checks or the explicit legacy-schema/ref migration descriptions.

## Suggested fixes

- Refuse symbolic destination refs before migration and cover the case with a
  preservation test.
- Replace the remaining launcher error text that identifies the product as
  Ask/kit.

## Parked refactor handoffs

None.

## Residual risks

- Full `./band verify` remains unverified for this exact commit. The checkpoint
  records the three live-model handoff failures and says the plan was not rerun
  after the final fixture rename.
- A legacy ref under an unallowlisted `refs/ask/` namespace makes migration
  fail closed and blocks the commands that invoke it. The current unit test
  confirms the ref is preserved on refusal; the affected commands and recovery
  guidance should be checked if such refs exist in user repositories.
- Three digest-bound current specs retain their original bytes by the recorded
  scope boundary. Legacy schema IDs and upstream URLs in those specs are not
  treated as rename defects here.

## Review verdict

**REJECTED** — fix the two findings, then rerun the required verification and
review the resulting candidate revision.
