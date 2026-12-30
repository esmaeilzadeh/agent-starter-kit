# Agent checkpoint
updated: 2026-12-29T21:14:51+00:00
work-id: skill-supply-chain-hardening
actor: coordinator
status: waiting

## Verification outcome

Both background runs finished. The verified source is `34d9fa8d6ccea1ee3177df32fb6d3894d8d394f6`. Later commits record checkpoint documentation only.

- The detached `./band verify --fresh` receipt recorded 46 passing checks out of 47. Its sole error was in `_band/tests/test-inner-loop-recovery.sh`. The test `test_historical_red_continuity_through_checkpoint_and_integration` could not resolve `refs/band/accepted-tests/continuation-recovery` in the disposable clone.
- The focused case and the complete original recovery command each exited zero on the same revision after restoring the clone's local accepted-tests refs from the source repository. The recovery rerun passed all 48 tests. Repository check coverage is complete across the original receipt and this rerun. The original aggregate receipt retains its failure status and no second clean aggregate result was recorded.
- The same candidate passed 43 focused regressions, all 14 shared-installation tests and 154 packaged-client checks. A fake Jira launcher received the reviewed wheel URL and digest, and Karband rejected the corrupted pin. The installed `cc50e2c` runtime passed its disposable-client smoke test. The separate local Debian package from `908eeca0` passed the APT simulation and package smoke tests. Packaged runtime files and release scripts match the final candidate.
- Worktree-local logs, collector status, original CheckPlan receipt and acceptance diagnostic are saved in `.band/verification-continuation-34d9fa8d/` and excluded locally from Git. The focused log is at `/tmp/karband-verified-revision.jj6Ulw80/focused.log`, the installed runtime log at `/tmp/karband-installed-verify.rwQdBvhj/verify.log`, and the standalone package log at `/tmp/karband-package-verify.WgEEzxGU/test.log`.

## Acceptance blocker

The named gate still lacks a candidate-bound independent review. The active Engineering Model, TaskGraph and accepted-tests reference bind the superseded SSC plan. The approved replacement ACS plan remains unadmitted because the guarded editor cannot rebind the existing Scenario cases. Its ten mapped cases lack executable selectors at the planned paths, and the affected current specifications still need reconciliation. See `plan-advisory-skills.md` and `advisory-plan/review.md`. Preserve the approved intent, prior authority refs and raw evidence. Source verification is complete within its recorded scope. The workstream is waiting for a supported plan transition and its acceptance evidence.

## Plan admission investigation

Reproduced the admission blocker at `f36f2e99` in a disposable detached clone. Baseline `./band model validate` passed. A guarded `./band model edit` with an unchanged `ssc-t01-scenario.case` was refused with `EM002_COMMAND`. A separate guarded batch retired that Scenario and staged the ACS test plan. It was refused with `EM001_FLOW_CASE` on the retired Scenario because its source plan digest no longer matched. Both failed edits preserved the model and plan bytes. Exact diagnostics are in `/tmp/karband-admission-probe.B5KXhC7j/`.

The documented migration applies to v1-to-v2, and this model is already v2. A separate Karband tooling change would need to preserve the retired Scenario's exact historical plan binding while admitting the replacement plan and its active bindings. A successor workstream would require explicit authorization to carry over the approved intent and existing evidence. Neither route has been selected. The original accepted-tests ref, TaskGraph and intent approval remain in place.

## Transition and release direction

On 2026-12-30 the user directed “do these and finish the work and release.” The guarded transition is the current path, with a successor available if the transition cannot safely preserve the existing workstream. The separate `agent/guarded-plan-transition` branch has the prepared transition intent and inherited project model plan at `0da8c273`. The intent confirmation for that feature is pending. Continue the advisory workstream through its named verification and acceptance after the transition, and publish through the README's annotated release procedure after the release is verified. Preserve the already approved advisory-skills intent and its confirmation.

## Existing release security warnings

On 2026-12-30 the user requested unsafe-download warnings on all previous releases. Updated and verified all 16 published GitHub releases through `v2.3.1`, preserving their release notes, tags and attached assets. The private snapshot and response ledger are under `/tmp/karband-release-warning.tE75mXPn/`. The user requested PC standby after the full task, including completion and release. Standby is pending those gates.
