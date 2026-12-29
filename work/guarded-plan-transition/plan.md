# Guarded plan transition implementation

The accepted specification is `specs/current/guarded-plan-transition.{md,json}` revision 1.

## Work breakdown

| Task ID | Outcome | Dependencies | Owned paths | Tests | Completion evidence |
| --- | --- | --- | --- | --- | --- |
| PT-01 | Guarded replacement of a reviewed, unstarted v2 plan | None | Exact paths in `inner-loop/tasks.yaml` | PT-E01, PT-E02, PT-E03, PT-E04 | Executed Red and Green, independent review, retained integration and repository verification |

One task covers the complete transition because document validity, authority, and dispatch are inseparable in its public behavior.

## Document change

Extend the guarded model editor to stage the coordinated replacement, including its TaskGraph. Resolve retired local references from captured immutable historical material and validate the exact old bindings. Validate new live bindings from the replacement documents. Reuse the existing snapshot digest, journal and guarded publication. Direct version changes without the transition continue through current entry points.

## Authority change

Extend the explicit coordinator plan acceptance path for an unstarted graph. Verify the exact source and reviewer digests, including the replacement graph. Serialize with the existing coordinator state lock, preserve the predecessor authority and checkpoint, and advance the new authority and checkpoint together using Git's ref transaction. A stale cache remains recoverable through the retained checkpoint. Fail closed if source, pin and checkpoint do not agree. Refuse an attempted or live task, including a task marked pending with recorded attempt evidence.

## Verification

Run four public CLI cases in disposable Git repositories. Assert positive old and new bindings, refusal with byte preservation, pin and checkpoint agreement, and rejection of stale review or live and attempted state. Use checked-in fixtures and synthetic evidence. Run the focused existing Engineering Model and traceability tests, followed by the repository CheckPlan and the named workstream gate. Exercise the approved advisory workflow in its own workstream after the tool change is reviewed and integrated.

## Escalation

Escalate any need to move existing workstream identity, transition a started graph, weaken review requirements, or change the approved behavior. Preserve the existing intent and evidence.
