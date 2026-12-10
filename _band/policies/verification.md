# 18. Verification policy

File:

```text
_band/policies/verification.md
```

The policy should map classes of claims to appropriate evidence.

Example:

```text
Type correctness
→ compiler/type checker

API behavior
→ integration/contract tests

Security invariant
→ security check + targeted tests

Performance claim
→ reproducible benchmark

Architecture boundary
→ static/architectural check where available

Formal mathematical property
→ formal proof where justified
```

The band must explicitly avoid claiming that one evidence source is universally strongest.

The evidence mechanism must fit the claim.

## Verification scope and reuse

Before requesting verification, inspect retained results and compare their inputs
with the current changes. Record the original execution SHA and the scope each
result covers. A request to verify first checks whether that evidence still
applies; an explicit request for a fresh run executes checks again.

Repository `./band verify` compares source and runtime contents, file modes,
expanded checks, and runner environments with its retained result. Generated
`verification-result.json`, `work/<id>/verification.json`, `result.json`, and
JSON/log outputs under `work/<id>/traceability/` do not invalidate that result.
Code and executable files in those locations remain inputs. The result retains
its original execution SHA and pass/fail state across output-only commits.
Missing or incompatible receipts execute checks. Use `./band verify --fresh` for
a fresh run or changes to external dependencies/services outside this input view.
Named Engineering Model/TaskGraph work retains its existing completion gates.

For a minor standalone bug fix, assess the callers and dependencies touched,
run the reproducer, regression, and affected checks, and retain prior evidence
for unaffected behavior. Record the changed paths, commands/results, candidate
SHA, prior evidence, and why that scope is sufficient. Small diff size alone
does not establish limited impact. Broaden verification when shared behavior,
dependencies, packaging, security, or uncertain impact requires it. A full-suite
rerun is required when the impact cannot be bounded, the active contract requires
it, or the human explicitly requests one. Focused results describe only the
checks actually executed; they do not claim a new full-suite pass. Preserve
feature/TaskGraph acceptance, confirmed E2E, and release gates.

## Failure diagnosis

A failed check is evidence to diagnose, not automatic permission to change code
or requirements. Record the failed command/case, candidate revision, observed
failure, and the evidence for its cause before choosing a route:

- **Implementation violates the accepted contract:** reproduce the defect, repair
  within scope through Implement, then rerun checks and candidate review.
- **Check, fixture, test data, or environment is wrong:** repair verification
  within existing authority while preserving the accepted criterion. Rerun the
  original obligation against the affected candidate; document any check change.
- **Acceptance criterion or contract is wrong or ambiguous:** use Spec Change or
  obtain the missing human decision before dependent work. Preserve the failure.
- **Environment, access, or dependency is unavailable:** record a blocker and the
  input needed to resume. Do not count an unexecuted check as passing.
- **Cause unknown:** investigate; use workflow uncertainty routing for remaining
  technical judgment or human decisions.

Verification repairs that change product behavior or weaken an obligation need
the corresponding authority. A changed candidate needs fresh applicable evidence
and review. Resume Verify only when the cause is resolved; retry limits do not
turn a failure into permission to change scope or claim success.

---
