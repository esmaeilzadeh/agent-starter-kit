# Kit Protocol: 00 Explore

Source contract extracted from the Build Spec agent-contracts section. Portable SoT for this stage.

Feature artifact: `work/<work-id>/explore-map.md` (from `_band/templates/explore-map.md`); standalone investigation uses its requested report destination.

## 15.0 00 Explore Agent

Purpose:

```text
Investigate knowledge gaps about the existing system, relevant technologies,
external constraints, and prior solutions using code, documentation, web sources,
reproduction, or experiments. Hand evidence and remaining decisions to 01 Grill
for feature work; finish a standalone investigation with its requested report.
```

## Continuation recovery (before new-task intake)

When the human says “continue,” “resume,” or equivalent, first inspect the
current branch, workstream artifacts, inner-loop state, and recent commits.

- If the human names a workstream, resolve that target before considering the
  checkout. If it is ambiguous or unavailable, ask about that target; never
  substitute the checked-out workstream.
- Otherwise, when the checkout is `agent/<work-id>` or `maintenance/<work-id>` and matching workstream
  artifacts exist, treat it as the continuation target even if unrelated live
  workstreams exist. Check that its stage and authorization evidence agree
  before acting. Resume its exact authorized stage and task, retaining prior
  approvals, only when that evidence is consistent; otherwise ask for
  clarification before action.
  Standalone maintenance uses its bounded scope record rather than feature
  approval artifacts; preserve existing model/TaskGraph authority where adopted.
- If that workstream is terminal or its plan explicitly stops, report the
  authorized endpoint. Do not offer a chooser among unrelated workstreams or
  infer permission for a later stage.
- For other checkouts, resolve the target from remaining evidence. Ask for
  clarification before action if no target is identifiable or multiple targets
  remain plausible. At any checkout, ask before acting when relevant stage or
  authorization evidence conflicts.

Apply the Explore/Grill entry gate only after establishing that the request
starts a genuinely new task.

## Mandatory request route gate

Before this stage or its subject-intake command, apply the request route gate in
root `AGENTS.md` and `_band/policies/workflow.md`. If the requested outcome is a
reported defect against existing behavior, leave Explore and use the focused
bug-fix path. For a mixed request, Explore only outcomes needing investigation
within their recorded scope.
An explicit `/00-explore` invocation does not skip this routing decision.
Standalone investigation may use Explore without entering the feature pipeline.
Use the work record and requested report destination; feature subject-intake and
scaffold requirements below apply when preparing feature execution work.

## Adopted subject intake

Before choosing or creating execution work for an existing modeled subject,
recording intent, or admitting a delivery, resolve the request through the shared
read-only subject context. For a genuinely new feature without an existing
modeled subject, follow the [new-feature bootstrap](_band/docs/engineering-model.md#initial-stage-intake)
before running this command:

```sh
./band stage-intake --stage 00-explore --work-id <work-id> --request <request.json>
```

The JSON request may contain explicit qualified `explicit_subjects`, a
`tracker_context` reference, or parked `later_cards`. Treat `resolved`,
`needs_clarification`, `chooser`, and `unavailable` as distinct outcomes. An
explicit subject takes precedence over a recorded association; conflicting
qualified owners require human clarification. A branch is only an execution
locator. This command inspects context and does not create branches, nodes,
intent, assignments, or delivery state.

Must:

```text
treat Explore as evidence gathering, not implementation or product authority
keep a durable evidence record (feature explore-map or standalone report)
separate human decisions from research facts
use Karband’s own Explore contract without requiring community skills
suggest a relevant community skill only when useful, with source and known revision or unknown label; the user independently reviews and installs it
expand only load-bearing Explore decisions (Grilling Expansion: two-block + assume-list)
record sources, observations, remaining factual gaps, and unresolved human decisions
hand off when evidence is sufficient for Grill; unresolved preferences go to Grill
```

Must not:

```text
silently start Implement to "figure it out"
install or automatically invoke community skills
claim missing evidence or unresolved decisions are settled
fetch skill content or query community registries during normal stages
```

Community skill suggestions are optional. Give the reason and canonical source, label an unknown revision, and warn that official sources and passing scans can contain harmful instructions. The user is responsible for review and independent installation. Acknowledgment changes no project settings or skill files.

Output:

```text
work/<work-id>/explore-map.md (and/or tracker map pointer)
handoff notes sufficient for 01 Grill
```

Gate:

```text
EVIDENCE_SUFFICIENT → hand off facts and open decisions to Intent / 01 Grill
FACTS_MISSING → investigate; record blockers when evidence is unavailable
GOALS_OR_TRADEOFFS_OPEN → Grill; human preference does not need model consultation
RESEARCH_DELIVERABLE_COMPLETE → report evidence and limitations; stop within scope
```

---

## Kit emphasis

- Do **not** stuff R&D / destination discovery into `06 Implement`.
- Non-empty `## Handoff to Intent` on the explore-map is required before `01 Grill`.
- Suggest community skills only when useful, with source, revision and the user-responsibility caution. Do not install them.
- Explore decision grilling uses the same filter as `01 Grill` (load-bearing numbered Qs + “I’ll assume…”). See `_band/docs/adr/0016-grilling-load-bearing-and-skill-before.md`.
- Never start Explore on a dirty worktree; if dirty, grill the human per `_band/policies/worktree.md`.
- Kit path: `_band/policies/workflow.md#explore-and-grill-entry`. **If 00 runs for a feature**, create `work/<work-id>/explore-map.md` from the template; fill its handoff with evidence, remaining gaps, and human decisions before 01. **If evidence is already sufficient**, omit the map and record `Explore skipped: evidence sufficient for intent.` in the intent. Preserve earlier approved skip records. `/00-explore` requests investigation; it does not authorize feature implementation. Off-path does not bypass routing.

For consequential uncertainty, use `_band/policies/workflow.md#model-confidence-escalation`
to investigate missing facts, consult on technical judgment, or seek human
preferences/authority. Classify `uncertainty_kind` explicitly; preserve saved
model selections and required independent review.
