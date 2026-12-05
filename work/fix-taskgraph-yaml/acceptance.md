# Acceptance

Route: reproduced bug fixes. The existing packaged-runtime, checkout-trust, and
verification contracts are recorded in `repair.md`, `trust-repair.md`, and
`verification-reuse.md`; no feature spec or TaskGraph governs this repair.

## Decision and authority

The human requested: “verify and accept, merge both in main and develop release”,
then specified code enforcement for generated-output-only commits, policy-based
assessment for minor fixes, and the source sync routing correction. The final
direction was to push the release after the fixes finish and put the PC into
standby. Acceptance and publication proceed under that recorded authorization,
subject to the applicable verification and package release checks.

Accepted implementation revision: `cbd2ffc8`. This includes the original runtime
and trust fixes verified at `7d8afbe5`, the verification-state fix in `5af317c4`,
and the regenerated Verify projections in `45bbb5b1`.

## Evidence and scope

- `verification.json`: all 44 original CheckPlan checks passed at `7d8afbe5`,
  including the 151-case installed client command journey and trust E2E.
- Six verification-state CLI cases and the original source/log-commit reproducer
  passed at `5af317c4`; source, contracts, executable files, and symlinks remain
  verification inputs. Repository result reuse preserves original execution SHA.
- Verify fail-closed, E2E contract, completion, and dispatcher checks passed.
- The 37-case traceability run had 33 passes, three optional skips, and one stale
  projection failure. Its sole failed case passed after regeneration at
  `45bbb5b1`; the other passing evidence remains applicable.
- The source sync regression and actual candidate `./ask sync` passed for the
  one-condition routing repair recorded in `cbd2ffc8`.

Review covered the runner, its environment and receipt validation, public CLI
flags/completion, generated projections, source/client sync paths, policy
entry points, and the installed package fixture. No full-suite rerun is claimed
for the follow-up fixes. Their focused checks and prior unaffected evidence
support acceptance; package CI remains a release obligation.

## Limits

The optional latency benchmark still lacks its retained execution ledger.
Interactive setup/UI were not executed. External dependency/service changes
require a fresh verification run. Named feature/TaskGraph completion gates remain
in force. The original remote client application has not been modified.
