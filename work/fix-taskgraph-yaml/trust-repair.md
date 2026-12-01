# Repeated checkout trust repair

Route: reproduced bug fix plus clarification of delegated trust authorization.
The human extended this repair: “the main issue is unnecessary recurrent
`askit trust` asking do it yourself and fix it permanently”, then requested
installation E2E coverage for that behavior. This authorizes using the public
trust command for reviewed changes within this work; it does not authorize
writing trust records directly or trusting unrelated executable changes.

## Reproduction and contract

Compiling an unchanged `_ask/scripts/check.py` with `py_compile` changes the
checkout identity solely by adding `__pycache__/check.cpython-310.pyc`.
The runtime-directory walker includes generated caches although the general
source walker already excludes them. The regression in `test_identity_scope`
failed before the fix with two different SHA-256 identities.

Prune regular `__pycache__` directories consistently in runtime walks and
expanded runtime symlink targets. Continue hashing source bytes, modes, explicit
bytecode files, and symlinks. Existing changed-source, moved-checkout, unsafe Git
configuration, and escaping-symlink guards remain enforced. The full five-case
launcher suite passes, including source changes that still invalidate trust.

The installed-client E2E compiles an unchanged local module twice and invokes
`check-clean` after each compilation without another trust operation. It then
changes source, expects trust refusal, restores source, and expects success.

The session instructions now tell agents to reuse explicit human authorization
and invoke the public terminal command themselves after reviewing the changed
inputs. Normal implementation permission alone does not grant checkout trust.
No persistent bypass or automatic acceptance of unknown source is introduced.

## Verification repairs

The source CheckPlan exposed two stale access-test fixtures. Its instruction
check still expected editor names removed by the earlier source-workflow
change. Its disposable start-work check inherited the outer `ASK_ROOT`, so it
probed this checkout instead of the fixture. The latter passes alone and fails
inside verification. Assert the current installed-command pointers and bind
that subprocess to its fixture explicitly; all five access tests pass.

The package smoke wrapper timed out after 180 seconds while its command sweep
was still running. Give only that full package journey 900 seconds; retain
the existing 180-second limit for other fixture commands. No assertion or
product behavior is removed.

## Managed sync and custom ignore rules

The first complete package E2E executed 151 command checks and found three trust
refusals after managed sync. Its generated-cache checks and scoped test-plan
edit/accept/run flows passed. A seven-second source reproduction showed that
custom rules appended after the managed `.gitignore` block make sync reorder
that file. The rollover incorrectly rejected this transaction metadata even
though `.gitignore` is outside the executable identity.

Ignore transaction entries absent from the current identity when reconstructing
the previously approved digest. Executable rows still require the exact native
agent allowlist and matching before/after hashes. A deleted executable cannot
match the previously approved manifest, so rollover still refuses it. The new
public-command regression fails before the repair and passes afterward; it also
checks that deleting unrelated source during a direct sync does not renew trust.
The package E2E keeps its custom ignore rule and its post-sync status assertions.

Final package E2E and source CheckPlan results are pending. The local shared
runtime was updated through the public pinned-source update command; no files
in the shared installation were edited directly.
