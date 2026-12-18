# Release v2.2.3

The human authorized publication after verification of the continuation guidance
repair. Both `origin/main` and `origin/develop` were at `6f0aef5` before release
preparation. The integrated patch release follows the procedure in the README.

The repair at `9b1e6e3` passed a fresh run of all seven client startup-hook tests
and the workstream smoke test with `init.defaultBranch=main` set for the fixture.
See [the repair record](repair.md) for the repository verification at `d1071a5`
and the failures reproduced on the unchanged base. The runtime guidance is
identical across these two revisions. The package check targets the annotated
release commit and verifies the guidance delivered to an installed client.
