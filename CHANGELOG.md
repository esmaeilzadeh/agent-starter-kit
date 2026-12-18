# Changelog

Unreleased kit changes are recorded on `develop`. Version tags `vMAJOR.MINOR.PATCH`
on protected `main` are human-authorized.

## v2.3.0

- Start new agent assignments with task-specific repository artifacts and record clarification in the relevant workstream document.
- Save and recover coordinator and child checkpoints with `karband agent-checkpoint save`, `read`, and `due`. The cooperative checkpoint interval defaults to 60 seconds.
- Confirm a model plan once per project and runtime. Later workstreams inherit it while keeping existing workstream decisions and overrides.

## v2.2.3

- Keep continuation requests on the Karband path when the requested branch name
  differs from the workstream branch convention.
