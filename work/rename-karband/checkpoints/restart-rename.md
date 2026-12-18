# Agent checkpoint
updated: 2026-12-18T05:17:03+00:00
work-id: rename-karband
actor: child:restart-rename
status: running

Assignment: restart-rename; work ID rename-karband; child assignment restart-rename.
Route/scope: behavior-preserving rename maintenance, isolated restart from b9f8a685. Primary worktree remains untouched and clean; latest repair checkout is `/tmp/karband-restart.zI3ebGhF/repair` at 131ced65.
Commits: 12dd0a8c, 60726816, 173f0eda, ba673fb0, 20edc2dd, 1b862e4f, 6ea6d5f0, 131ced65 (coordinator to pin/transfer as needed).
Evidence: focused tests passed for agent checkpoints (7), credentials (5), client workflow hooks (7, actual v2.0.1 upgrade), verification env allowlist, shell confirmation, completion, canonical sync, first-run, self-install, Codex parity, shared runtime. Full candidate ./band verify pending; do not claim completion.
Preserved: old digest-bound specs remain exact; work/** outside rename stream is untouched. 63 ask-* schema identifiers and refs/ask plus ask-locks remain wire/storage compatibility names pending a versioned migration. Legacy ASK_* env aliases are limited to user-input compatibility.
Open: full verification; independent review; residual URL/name audit; schema/ref migration decisions. No publish or installed runtime migration.
