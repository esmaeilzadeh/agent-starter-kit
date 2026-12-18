# Rename candidate verification state

Latest candidate: local branch `maintenance/rename-karband-restart`, based on
the authorized develop restart. This is not a release candidate yet.

## Passed

- `./band sync`
- Packaged client integration: `python3 -m unittest discover -s _band/tests -p 'test_shared_*.py'` — 14 tests passed, including 154 packaged command assertions with 0 failures and the bundled-Python constraint.
- Traceability integration entry points: 10 tests passed, 2 skipped.
- Traceability migration: 2 tests passed.
- Workflow reference store, project capture, and E2E: 14 tests passed.
- Legacy ref migration: 3 tests passed, including idempotence, divergent collision preservation, and unknown namespace refusal.
- Launcher, completion, install/upgrade, record-run, check-workstream guidance, and start-work dual-lock checks passed in focused runs.
- `python3 -m compileall -q _band/scripts .agents/band`, `bash -n band karband _band/scripts/band-complete.sh`, and `git diff --check` passed.
- Protected digest-bound specs remain byte-identical to the restart base.

## Still blocked

- Latest full `./band verify` ran on `a3436f75d4c2a65fa7c482f2c9c2328410e98b0e`
  with a temporary adapter reporting the user-confirmed Luna identity. All
  CheckPlan entries passed except the same three inner-loop checks. The
  verification environment intentionally strips `BAND_MODEL_RUNTIME_ADAPTER`,
  so that assumption did not reach those commands.
- Those three commands were rerun directly on the same code revision with the
  adapter and `BAND_RUNTIME` explicitly set: recovery passed 48 tests,
  reliability passed 30 tests plus 13 milestone tests, and `test-inner-loop.sh`
  passed. Logs are `/tmp/karband-recovery-a3436f75-luna-assumed.log`,
  `/tmp/karband-reliability-a3436f75-luna-assumed.log`, and
  `/tmp/karband-inner_loop-a3436f75-luna-assumed.log`.
- The rerun exposed and fixed preserved-history compatibility in commit
  `a3436f75`: the disposable P1 fixture now binds its updated spec digest;
  legacy accepted policy identities and historical runner paths remain
  readable; isolated verification receives the selected runtime root. Historical
  `work/**` artifacts were not edited.
- Final full `./band verify` ran on `611ab1813025d2c043af250586c566a38b1f2e0e`
  and exited 1. Its only failing CheckPlan entries were
  `test-inner-loop-recovery.sh` (32/48 failures),
  `test-inner-loop-reliability.sh` (24/30 errors), and `test-inner-loop.sh`.
  Each failure requests a live Codex handoff to `/model gpt-6-luna` followed by
  `/status`; this session cannot perform that UI handoff. All remaining plan
  entries passed, including traceability (37 tests) and packaged client
  integration (14 tests, 154 command assertions, 0 failures).
- The requested independent review used `gpt-6-luna` xhigh. It found and
  resolved two migration/launcher findings, then found no issue in the Debian
  test guidance update. The `gpt-6.1-sol` reviewer was unavailable in this
  account.
- Verification warns that historical `work/**` traceability logs are tracked.
  They remain untouched under the explicit preservation boundary.
- The candidate tree was clean after verification. `askit check-clean` cannot
  operate on this temporary off-path clone because it is not AskIt-bound; the
  primary checkout's session and access checks passed.

The user authorized merge to `develop`/`main`, pushes, and package publication
only if every required check passes. Since the final plan failed, no merge,
push, or package publication was performed. Full log:
`/tmp/karband-restart.zI3ebGhF/final-checkplan-611ab181.log`.
