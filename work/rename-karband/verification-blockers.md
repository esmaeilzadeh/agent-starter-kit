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

- The last full `./band verify` run failed the three inner-loop checks because
  the active Codex session must be switched with `/model gpt-6-luna` and
  verified with `/status`. The current session cannot perform that UI model
  handoff. That run also failed the old `test-ask.sh` check; it was renamed to
  `test-band.sh`, which passed afterward. The full plan was not rerun after
  that final filename change.
- The required independent 07 Review could not start: the requested saved
  review model `gpt-6.1-sol` is unsupported by this ChatGPT Codex account.
- Verification warns that historical `work/**` traceability logs are tracked.
  They remain untouched under the explicit preservation boundary.

The user authorized merge to `develop`/`main`, pushes, and package publication
only if every required check passes. None of those external actions have been
performed.
