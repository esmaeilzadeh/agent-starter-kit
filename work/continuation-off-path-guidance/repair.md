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
checks that the Cursor and Codex session hooks deliver it. Adding branch choices
requires feature approval.

## Verification

- Candidate `d1071a5de6e4e8aa71d60c56db49ab80fcc1ef4e` passed all seven tests in
  `python3 -m unittest discover -s _ask/tests -p test_client_workflow_hooks.py`.
  The new assertion failed before the session instruction was added.
- Installed `askit verify` ran 45 checks on detached candidate `d1071a5`.
  Forty-one passed, including the startup hooks and packaged client tests.
  All four failing checks reproduced on base `6f0aef5` with the same installed
  runtime or Git configuration.
- Both shell fixtures passed on the candidate with a per-command
  `init.defaultBranch=main` override. The three traceability failures passed
  using source Python. The installed recovery suite had eight existing failures,
  including the bundled runtime's missing `yaml` and the checkout's missing
  accepted-tests ref. All eight recurred on the base.
