# Scoped test-plan validation without PyYAML

Route: bug fix, authorized by the client's reported AskIt 2.2.1 failure.
Baseline: `ae21a30d` on `develop`; repair branch: `fix/taskgraph-yaml`.

## Existing contract and reproduction

Packaged AskIt ships a private Python without third-party site packages. Model
edits must validate structured test plans with task scopes using that runtime.
Before production changes, a disposable `workbench_model` fixture reproduced
`ModuleNotFoundError: No module named 'yaml'` from `canonical.diagnostics` through
both `python3 -S -m engineering_model validate` and `edit`. The CLI regression
then failed through the candidate `./ask model edit` with the same traceback.

The canonical validator was the only PyYAML import in the Engineering Model,
TaskGraph, and traceability runtime paths. TaskGraph loading, workbench projection,
workflow admission, and traceability already use the bundled `yaml_lite` parser.
The Debian builder deliberately removes site packages.

## Scope and repair

Reuse `inner_loop.yaml_lite.parse_yaml` in canonical validation, decoding captured
graph bytes as UTF-8. Preserve the existing canonical error for an unavailable
or invalid graph, including decoding and parsing failures. The shared validator
serves snapshot validation, admission, and transactional edits; no caller or
package dependency change is needed. Client approvals and workflow gates remain
in place; no client application work is performed.

Regression coverage uses the real candidate `./ask model edit` with Python `-S`,
verifies the published model change, and checks malformed graph diagnostics.
The Debian client journey also creates a scoped test plan through model edit,
using the bundled interpreter with host Python blocked.

## Verification

- Regression failed before the production fix with the reported missing-yaml error.
- All three Engineering Model CLI journeys pass after the fix.
- Final installed `askit verify` passed all 44 CheckPlan checks at
  `7d8afbe5fd84f7538a8c48d3e8738461f4dbcfc9`; receipt: `verification.json`.
- The package installation E2E passed 151 client command checks with zero failed
  assertions across all 25 advertised command families. Every nested command's
  help was exercised; the scoped plan was edited, accepted, and executed using
  bundled Python with host Python blocked.
- Launcher trust: all five tests pass. Client transactions: all 11 tests pass.
  The full CheckPlan also passed 14 shared-runtime tests, 48 recovery tests,
  43 reliability cases, and 37 traceability tests.
- The broader Engineering Model suite passed 66 of 67 cases. Its optional pilot
  latency benchmark is blocked by a missing retained execution ledger. Replaying
  with the baseline canonical validator reports the same missing-ledger error.
  No performance claim is made.

The human extended scope to repairing recurring trust prompts and handling trust
without further manual handoffs; see `trust-repair.md`. The local shared runtime
was updated through the public pinned-source command to the verified commit.
Package setup is checked through its human-only help path; UI is checked for its
documented missing-Streamlit diagnostic in the minimal runtime. All installations
used for E2E were disposable. No remote client code was changed, and no public
release or push was performed.
