# Scoped test-plan validation without PyYAML

Route: bug fix, authorized by the client's reported AskIt 2.2.1 failure.
Baseline: `ae21a30d` on `develop`; repair branch: `agent/fix-taskgraph-yaml`.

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
- Broader source and package verification pending.

No release or client installation is authorized by this repair request.
