# Verification retained across generated-output commits

Route: reproduced bug fix, extending the current repair before its authorized
acceptance, merge into main/develop, and release. The human requested a code
condition for logs-only commits, and a policy decision for minor bug fixes.

The original repository CheckPlan passed all 44 checks at `7d8afbe5`; its
151-check package journey passed. Commit `e3b1c712` only recorded that evidence.
The agent unnecessarily started another full CheckPlan and stopped it after the
human questioned the repetition. That interrupted run does not replace the
committed passing receipt in `verification.json`.

A disposable repository reproduced the code behavior through candidate
`./ask verify`: one source commit and one traceability-log-only commit executed
the check twice. The regression also demonstrated that failed results were
replaced and rerun instead of retained. Both cases failed before the repair.

Repository verification now fingerprints tracked and untracked nonignored
inputs, runtime contents, file modes, expanded checks, and runner environments.
Only recognized generated JSON/log outputs are excluded. Source files,
executable files, and symlinks in report directories remain inputs. Reuse
requires an ancestor execution revision, a compatible complete receipt, unchanged
inputs, and clean source. The original execution SHA and pass/fail result remain
unchanged. Missing/legacy receipts run checks. `--fresh` requests a new run.
Named Engineering Model/TaskGraph completion gates remain in force; repository
result reuse does not grant feature acceptance or waive those gates.

The session, Verify contract, and source-workflow pointers now select evidence
using the verification policy. A bounded minor standalone fix runs its reproducer,
regression, and affected checks and records the impact assessment and prior
unaffected evidence. Broad/uncertain impact, explicit full-run requests, and
existing contract/release obligations require broader verification.

The original CLI reproducer now executes its check once. Regression coverage
checks pass/fail retention, explicit fresh runs, log deletion, source/test/config/
spec/plan changes, dirty source, legacy receipts, and executable/symlink output
paths. The package installation smoke also commits a log, compares the retained
receipt byte-for-byte, and executes an explicit fresh run. External dependencies
and services are outside the fingerprint; changes to them require `--fresh`.

## Focused verification and sync repair

At `5af317c4`, all six verification-state CLI tests passed; the original
reproducer executed its check once. The verify fail-closed, E2E contract,
completion, and dispatcher scripts also passed. The 37-case traceability suite
had one failure from three stale Verify projections, with three optional cases
skipped. Regenerating the projections in `45bbb5b1` repaired it; the single failed
`test_I09_runtime_agent_sync_preserves_candidate_tree` passed on its focused
rerun. The other passing cases were retained.

The human also identified the separate source sync routing conflict. Candidate
`./ask sync` reproduced `cannot install bindings over the shared runtime itself`
because `.ask/binding.json` selected client binding even when root and runtime
were the same directory. The dispatcher now uses the source generator for that
case. The canonical sync regression invokes the candidate launcher with a
binding present; it failed before the one-condition repair and passes after it.
Candidate `./ask sync` also succeeds in the actual source checkout and leaves
the regenerated projections unchanged. No new full-suite run was requested.
