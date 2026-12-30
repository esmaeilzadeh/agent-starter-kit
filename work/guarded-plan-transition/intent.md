# Intent: guarded replacement of a Karband v2 plan

## What

Give a Karband coordinator a supported, guarded way to replace the approved execution plan in an existing Engineering Model v2 workstream whose previous tasks have never started. Retire the superseded model nodes while preserving their identities, exact historical case bindings, and review history. Admit the replacement specification, model, test plan, and pending TaskGraph with their new live bindings. Preserve the required independent review and explicit coordinator admission before any replacement task becomes executable.

## Why

The approved advisory-only skills plan is blocked by the prior bundle plan. The guarded editor refuses Scenario case changes, and a retired Scenario still resolves against the replaced plan. The transition should preserve the original evidence and make the new plan usable in the same workstream.

## Non-goals

Automatic transfer to a successor workstream, recovery of an active or previously attempted graph, rewriting historical approvals or results, and changes to unrelated model behavior. If the existing workstream cannot safely transition, assess the authorized successor route with the same evidence and review requirements.

## Known assumptions

- The coordinator is the operator. The first supported transition covers an existing v2 workstream with a clean source checkout, a reviewed replacement plan, an intact retained checkpoint, and only unstarted tasks with no active or resumable writers.
- Historical cases continue to resolve to their exact retained plan identity. Live cases resolve to the current canonical plan. A failed or stale transition preserves the existing authority and working documents. A successful transition leaves coherent documents and a reconciled task checkpoint.
- Guarded document edits, independent review, and existing coordinator and acceptance gates supply the required authority. The already approved advisory-skills intent stays valid across the transition. Source verification and release are separate completion steps.
- Reuse the repository's 2026-12-15 Codex project plan. The active Codex orchestrator implements the work without a required model switch.

## Open questions

Complete-intent approval is pending. The command shape and storage layout are engineering decisions within the above scope.

## Human decisions

The user authorized pursuing the guarded transition and completing and releasing the advisory-skills work on 2026-12-30. This document presents the complete transition intent and assumptions for the required separate approval.

Explore skipped: evidence sufficient for intent. The existing workstream checkpoint at `d089b2a3` records the public guarded-editor reproductions for a Scenario case revision and a retired Scenario against the replacement plan.

## E2E

Applicability: `applies`.

In disposable Git repositories, create a v2 workstream with an approved plan and unstarted tasks. Exercise the guarded transition to a reviewed replacement and confirm the new live cases and pending tasks resolve, the retired cases retain their old digests, and historical evidence is intact. Probe stale input, invalid replacement bindings, and an active task, and verify that refusal preserves the prior state. Apply the supported path to the advisory-skills workstream with its approved intent, run its mapped cases and acceptance checks, and reset or remove the disposable fixtures.
