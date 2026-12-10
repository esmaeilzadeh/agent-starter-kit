# Band Protocol: 05 Plan

Source contract extracted from the Build Spec agent-contracts section. Portable SoT for this stage.

Output: `work/<work-id>/plan.md` (template `_band/templates/plan.md`).

The feature requirements below derive from an accepted spec. For behavior-preserving
maintenance, use the existing contract and a concise work record with scope,
preserved invariants, and verification; no new feature spec or feature approval is
required. Standalone investigation/review stops at its authorized deliverable.
Follow `_band/policies/workflow.md#investigation-review-and-maintenance`.

## 15.5 05 Plan Agent

Purpose:

```text
Derive the implementation plan from an accepted specification.
```

Must:

```text
reference exactly one accepted spec
identify affected components
identify dependencies
identify verification steps
identify escalation points
identify possible spec-change triggers
decompose implementation into one or more reviewable tasks before implementation
give every task a stable ID, outcome, dependencies, owned paths, and completion evidence
map every planned test case to the task that it verifies
```

Must not redefine the requirement.

---

## Band emphasis

- Planning assumes a clean worktree and a dedicated `agent/<work-id>` branch (create via `./band start-work <work-id>` if not already on one).
- The resulting plan must be executed with **one branch only** for that work-id; do not spawn parallel related branches that touch the same files.
- Execution of the plan (Implement onward) must **commit after each meaningful step on `agent/<work-id>` without waiting for the human to ask** — the work branch is the safety boundary; see `_band/policies/worktree.md`.
- After a defaults-OK confirm, **prepare** this plan without a second bless (`_band/policies/workflow.md`). Do not skip the `plan.md` artifact while staying on the band path.

## Model spawn (optional)

When this stage’s resolved model differs from the parent, or an explicit override is set, you may spawn the generated Plan subagent. The child drafts the plan. The parent presents it, talks to the human if needed, and writes `plan.md`.

## E2E

Map the spec’s E2E contract to tooling and isolation. `not_applicable` plus reason is valid. Missing E2E with no reason refuses this plan.

## Structured test evidence

Prepare both `work/<work-id>/inner-loop/tasks.yaml` and `work/<work-id>/test-plan.json`.
Populate the required `work/<work-id>/engineering-model.json` alongside them.
Reference every planned test by its canonical case ID and link its Scenario
with the exact v2 case binding. Record product Tasks with explicit execution
aliases and uniquely resolvable spec/plan context; retain the TaskGraph's IDs.
Preserve existing model IDs, decisions and history through guarded edits
(`_band/docs/engineering-model.md`). A seed model alone is not a completed Plan.
Run `./band model validate --work-id <work-id>` and
`./band check-workstream <work-id>` before implementation; missing model task/test
links must be completed before handing off.

The plan's Work breakdown table and task graph must describe the same tasks. A task
is a bounded implementation outcome, not a placeholder for an unresolved future
decision or the entire workstream. Use one task when the change is a single
cohesive deliverable; record why splitting it would create artificial boundaries.

Give each task an ID, outcome, dependency IDs, non-overlapping owned-path globs,
completion evidence, and the test IDs that verify it. Split independent outcomes
when they have distinct reviewable results; sequence tasks that share files.
Populate `test-plan.json`'s `task_scopes` with the exact task IDs and assign each
planned test case to its responsible task. A task with no executable test needs a
specific verification rationale in the plan. Preserve the graph's IDs in task
results and evidence so completed work can be inspected by task.

Run the graph and contract checks, then independently review and pin the exact
specification, task graph, and test mapping before implementation. Implementation
does not begin while any task, test, or dependency is missing from that reviewed
contract. If implementation discovers another deliverable, update the plan and
obtain review of the amended contract before starting it.

Contract, authority, commands and migration: `_band/docs/spec-test-traceability.md`.

For consequential uncertainty, use `_band/policies/workflow.md#model-confidence-escalation`
to investigate missing facts, consult on technical judgment, or seek human
preferences/authority. Classify `uncertainty_kind` explicitly; preserve saved
model selections and required independent review.
