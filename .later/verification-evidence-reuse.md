# Apply verification evidence reuse consistently

- **Status:** parked
- **Found during:** `guarded-plan-transition`, 2026-12-30
- **Start later:** immediately after the current advisory-skills work and release
- **First stage:** Route the outcome and inspect the existing verification and acceptance contracts
- **Tags:** workflow, verification, evidence, testing
- **Attribution:** human direction during transition verification, candidate `3fe84de640f0cfcb749e6239d69d09ff1e99a4b5`
- **Affected responsibilities:** verification selection, evidence retention, and continuation
- **Publication status:** published on local develop, with a topic ref for remote handoff

## Why

Repeated full verification can delay a release when previously executed checks remain applicable. The user requested evidence reuse as a general rule after observing another full run following a bounded change.

## Proposed What

Inspect retained results, their exact source and execution inputs, and the changes since those results before starting or repeating a verification process. Reuse applicable evidence. Run affected checks for behavior changes, failures, or uncertain impact. Respect explicit fresh-run requests and required acceptance and release gates. Preserve the original execution revision and scope in the resulting evidence.

## Note

Start this work immediately after the current release work. The separate current request to place the PC in standby remains pending until authorized work is finished.
