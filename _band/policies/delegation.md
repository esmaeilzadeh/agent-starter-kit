# Delegation and recovery

Use the native runtime to start each new assignment with fresh context. Supply
the work ID, task ID, approved scope, existing authority and artifact paths,
required runtime instructions, and relevant source access. Do not copy the
coordinator's transcript. Inspect the active native tool schema before choosing
fresh-context controls; Codex callables can differ. On same-assignment resume,
continue with that assignment's own retained history.

Clarification: when information is missing, checkpoint `waiting` and return the question with
its task and artifact references. The coordinator records the answer in the
existing authoritative artifact under its approval rules, checkpoints the next
action, and resumes that assignment. Native messaging may carry the same
question and answer references.

Keep `work/<work-id>/checkpoints/coordinator.md` for the coordinator and
`work/<work-id>/checkpoints/<assignment-id>.md` for each child. Save concise
Markdown with the current scope, authority references, progress, changed files
and commits, verification, questions, decisions and reasons, uncertainties, and
next actions. The coordinator also records the stage, approvals, and child
logical/native IDs and checkpoint paths when available. Exclude credentials and
private chain-of-thought. A note records operational state; it grants no
execution, approval, runner, or verification authority.

```sh
./band agent-checkpoint save --work-id <id> --actor coordinator \
  --status running < summary.md
./band agent-checkpoint save --work-id <id> --actor child \
  --assignment-id <assignment> --status waiting < summary.md
./band agent-checkpoint read --work-id <id> --actor child \
  --assignment-id <assignment>
./band agent-checkpoint due --work-id <id> --actor coordinator
```

Save `running`, `waiting`, `interrupted`, or `complete` immediately at workflow
transitions and completion. At available execution boundaries during active work,
save when due. `BAND_SUBAGENT_CHECKPOINT_INTERVAL_SECONDS` sets the positive
integer interval; its default is 60 seconds. A missing note is due. Due checks
never gate a transition save, and long native calls may delay a cooperative
update.

On recovery, read the relevant checkpoints and authority references, then check
actual Git and runner state, available budget, approved scope, and one-writer and
clean-tree gates before continuing. Notes do not replace TaskGraph state, resume
a native session, extend budget, replay work, or grant approval. Commit notes at
meaningful boundaries with the rest of the work; interval writes do not need
separate commits. Verification may retain its receipt across changes to regular
nonexecutable checkpoint Markdown. Executable files, symlinks, and source changes
remain verification inputs; the clean-tree gate still requires source changes to
be committed or reconciled.
