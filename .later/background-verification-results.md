# Retain background verification results across sessions

- **Status:** parked
- **Found during:** `guarded-plan-transition`, 2026-12-30
- **Start later:** after the current advisory-skills work and release, alongside the verification evidence reuse follow-up
- **First stage:** Investigate existing background execution and result retention, then route any missing behavior
- **Tags:** workflow, verification, background, continuation
- **Attribution:** human request following the detached verification collector used for candidate `34d9fa8d`
- **Affected responsibilities:** verification execution, result retention, and session continuation
- **Publication status:** published on local develop, with a topic ref for remote handoff

## Why

Long-running tests can outlast the active chat. The prior verification used a one-off collector to retain live logs and the final receipt in the worktree. A later session needs a reliable status and the original evidence to continue.

## Proposed What

Check whether Karband already supports background verification and durable collection. If coverage is missing, provide a supported way to run eligible tests in the background, retain live logs and the final receipt in the worktree, and expose `status.json` for continuation after a chat ends. Record an interrupted outcome when a test exits without a result. Preserve the exact tested revision and distinguish a passing receipt from an interrupted or failed run.

## Note

Review the interaction with the parked `verification-evidence-reuse` workstream and retain required acceptance and release gates.
