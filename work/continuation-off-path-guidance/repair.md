# Continuation guidance after a branch mismatch

The user reported that asking to continue from a branch outside the
`agent/<work-id>` convention led to an off-path prompt. Existing policy reserves
off-path mode for an explicit human request. A branch-name mismatch should
produce the branch requirement and any available on-path continuation choices.

In a temporary Git repository, `./ask check-workstream demo --allow-dirty`
accepted the approved fixture on `agent/demo`. It rejected `x` and `agent/y`
created at the same commit, in both cases reporting that the branch was not
dedicated to `demo`. The exact chat response was reported by the user. The
startup-hook test reproduced the missing branch guidance in the shipped prompt.

The fix adds the branch recovery rule to the canonical session instructions and
checks that the Cursor and Codex session hooks deliver it. The checker and
workstream authorization rules are unchanged by this repair. Expanding the
allowed branch choices is a separate feature.
