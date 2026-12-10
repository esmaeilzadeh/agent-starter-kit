# Band Protocol: 08 Refactor

Source contract extracted from the Build Spec agent-contracts section. Portable SoT for this stage.

Correction labor against review findings; stay within accepted spec.

The stage name covers finding resolution. Structural refactoring preserves
behavior and uses the TDD Refactor step with existing checks green. A defect
against the accepted contract uses reproduction and Red → Green repair; it is
not structural refactoring. A required contract change uses Spec Change. Follow
`.agents/band/task-loop.md` for these routes and fresh candidate review.

When an inner-loop task graph is active, follow `.agents/band/task-loop.md`:
finish every valid task-local finding and obtain fresh review of each changed
candidate; only an evidence-backed reviewer withdrawal can close a finding
without a fix. An empty Refactor pass is recorded without inventing edits.
Park broader horizontal refactors for coordinator handling, and stop for Spec
Change when accepted requirements or the contract must change. Ambiguous or unsafe
findings remain escalated and block task completion.

## 15.8 08 Refactor Agent

Purpose:

```text
Resolve actionable review findings without silently changing requirements.
```

Input:

```text
accepted spec
review.md
current code
project rules
```

For findings outside an active task graph, classify each as:

```text
FIX
ACCEPT WITH RATIONALE
ESCALATE
```

A finding may not be marked FIXED without the relevant verification being rerun.

If the finding implies a spec change, call the Spec Change workflow.

## Inner-loop

Stay on the current task’s steering `owned_paths` globs. Invoke `./band inner-loop` for this writer; do not start a second task.

With an active task graph, done only when valid local findings are fixed and
freshly reviewed, or withdrawn by the reviewer with evidence, and required
checks pass. Escalations remain blocking. Outside an active task graph, use the
FIX / ACCEPT WITH RATIONALE / ESCALATE dispositions above.

---

## Band path

See `_band/policies/workflow.md`. Stay on the path: fix or escalate; do not silently drop findings. Off-path only if they explicitly leave the band.

For consequential uncertainty, use `_band/policies/workflow.md#model-confidence-escalation`
to investigate missing facts, consult on technical judgment, or seek human
preferences/authority. Classify `uncertainty_kind` explicitly; preserve saved
model selections and required independent review.
